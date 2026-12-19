// Socksicle-owned WFP filters; no Windows Firewall profile changes.
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0A00
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#include <netioapi.h>
#include <ipifcons.h>
#include <initguid.h>
#include <fwpmu.h>
#include <algorithm>
#include <array>
#include <cstring>
#include <cwchar>
#include <initializer_list>

namespace {
const GUID provider{0xb3a047b9, 0x436d, 0x4ea2, {0xa8,0x04,0xb7,0x36,0x29,0x1d,0xc0,0x7f}};
const GUID sublayer{0x2aae3323, 0xd60c, 0x48a5, {0x93,0x36,0x08,0xeb,0x71,0x1d,0x6c,0x77}};
wchar_t label[] = L"Socksicle Kill Switch";
struct Layers {
    const GUID &connect, &accept, &transport, &packet, &forward;
};
const Layers layers[] = {
    {FWPM_LAYER_ALE_AUTH_CONNECT_V4, FWPM_LAYER_ALE_AUTH_RECV_ACCEPT_V4,
     FWPM_LAYER_OUTBOUND_TRANSPORT_V4, FWPM_LAYER_OUTBOUND_IPPACKET_V4, FWPM_LAYER_IPFORWARD_V4},
    {FWPM_LAYER_ALE_AUTH_CONNECT_V6, FWPM_LAYER_ALE_AUTH_RECV_ACCEPT_V6,
     FWPM_LAYER_OUTBOUND_TRANSPORT_V6, FWPM_LAYER_OUTBOUND_IPPACKET_V6, FWPM_LAYER_IPFORWARD_V6},
};
constexpr DWORD transaction_wait_ms = 2500;

template<class T> void release(T *&object) {
    if (object) {
        void *ptr = object;
        FwpmFreeMemory0(&ptr);
        object = nullptr;
    }
}

struct Engine {
    HANDLE handle = nullptr;
    DWORD open() {
        FWPM_SESSION0 session{};
        session.txnWaitTimeoutInMSec = transaction_wait_ms;
        return FwpmEngineOpen0(nullptr, RPC_C_AUTHN_WINNT, nullptr, &session, &handle);
    }
    ~Engine() { if (handle) FwpmEngineClose0(handle); }
};
struct AppId {
    FWP_BYTE_BLOB *value = nullptr;
    ~AppId() { release(value); }
    DWORD load(const wchar_t *path) { return FwpmGetAppIdFromFileName0(path, &value); }
};

using Condition = FWPM_FILTER_CONDITION0;

Condition u8(const GUID &key, UINT8 number) {
    Condition c{};
    c.fieldKey = key;
    c.matchType = FWP_MATCH_EQUAL;
    c.conditionValue.type = FWP_UINT8;
    c.conditionValue.uint8 = number;
    return c;
}
Condition u16(const GUID &key, UINT16 number) {
    Condition c = u8(key, 0);
    c.conditionValue.type = FWP_UINT16;
    c.conditionValue.uint16 = number;
    return c;
}
Condition u32(const GUID &key, UINT32 number) {
    Condition c = u8(key, 0);
    c.conditionValue.type = FWP_UINT32;
    c.conditionValue.uint32 = number;
    return c;
}
Condition luid(const GUID &key, UINT64 &value) {
    Condition c = u8(key, 0);
    c.conditionValue.type = FWP_UINT64;
    c.conditionValue.uint64 = &value;
    return c;
}
Condition app(FWP_BYTE_BLOB *id) {
    Condition c = u8(FWPM_CONDITION_ALE_APP_ID, 0);
    c.conditionValue.type = FWP_BYTE_BLOB_TYPE;
    c.conditionValue.byteBlob = id;
    return c;
}
Condition loopback() {
    Condition c = u32(FWPM_CONDITION_FLAGS, FWP_CONDITION_FLAG_IS_LOOPBACK);
    c.matchType = FWP_MATCH_FLAGS_ALL_SET;
    return c;
}

struct Address {
    UINT32 ipv4 = 0;
    FWP_BYTE_ARRAY16 ipv6{};
    bool v6 = false;

    bool load(const wchar_t *address) {
        IN_ADDR v4{};
        if (InetPtonW(AF_INET, address, &v4) == 1) {
            ipv4 = ntohl(v4.S_un.S_addr);
            return true;
        }
        v6 = InetPtonW(AF_INET6, address, &ipv6) == 1;
        return v6;
    }
    Address mapped() const {
        Address result{};
        result.v6 = true;
        result.ipv6.byteArray16[10] = result.ipv6.byteArray16[11] = 0xff;
        const UINT32 network = htonl(ipv4);
        std::memcpy(result.ipv6.byteArray16 + 12, &network, sizeof(network));
        return result;
    }
    Condition remote() {
        if (!v6) return u32(FWPM_CONDITION_IP_REMOTE_ADDRESS, ipv4);
        Condition c = u8(FWPM_CONDITION_IP_REMOTE_ADDRESS, 0);
        c.conditionValue.type = FWP_BYTE_ARRAY16_TYPE;
        c.conditionValue.byteArray16 = &ipv6;
        return c;
    }
};

Condition prefix6(FWP_V6_ADDR_AND_MASK &prefix) {
    Condition c = u8(FWPM_CONDITION_IP_REMOTE_ADDRESS, 0);
    c.conditionValue.type = FWP_V6_ADDR_MASK;
    c.conditionValue.v6AddrMask = &prefix;
    return c;
}

bool equal(const Condition &a, const Condition &b) {
    if (a.fieldKey != b.fieldKey || a.matchType != b.matchType ||
            a.conditionValue.type != b.conditionValue.type) return false;
    const auto &x = a.conditionValue;
    const auto &y = b.conditionValue;
    switch (x.type) {
    case FWP_UINT8: return x.uint8 == y.uint8;
    case FWP_UINT16: return x.uint16 == y.uint16;
    case FWP_UINT32: return x.uint32 == y.uint32;
    case FWP_UINT64: return *x.uint64 == *y.uint64;
    case FWP_BYTE_ARRAY16_TYPE:
        return !std::memcmp(x.byteArray16->byteArray16, y.byteArray16->byteArray16, 16);
    case FWP_BYTE_BLOB_TYPE:
        return x.byteBlob->size == y.byteBlob->size &&
               !std::memcmp(x.byteBlob->data, y.byteBlob->data, x.byteBlob->size);
    case FWP_V6_ADDR_MASK:
        return x.v6AddrMask->prefixLength == y.v6AddrMask->prefixLength &&
               !std::memcmp(x.v6AddrMask->addr, y.v6AddrMask->addr, 16);
    default: return false;
    }
}

struct Transaction {
    HANDLE handle;
    DWORD error;

    Transaction(HANDLE engine, bool readonly) :
        handle(engine), error(FwpmTransactionBegin0(handle, readonly ? FWPM_TXN_READ_ONLY : 0)) {}
    DWORD finish() {
        if (!error) error = FwpmTransactionCommit0(handle);
        if (error) FwpmTransactionAbort0(handle);
        return error;
    }
    bool proceed(DWORD status) {
        if (!error) error = status;
        return !error;
    }
    void filter(const GUID &layer, bool permit, std::initializer_list<Condition> conditions = {}) {
        if (error) return;
        // A permit only overrides our own catch-all. It must not bypass other providers.
        std::array<Condition, 5> rows{};
        std::copy(conditions.begin(), conditions.end(), rows.begin());
        FWPM_FILTER0 rule{};
        rule.displayData.name = label;
        rule.providerKey = const_cast<GUID *>(&provider);
        rule.layerKey = layer;
        rule.subLayerKey = sublayer;
        rule.flags = FWPM_FILTER_FLAG_PERSISTENT;
        rule.action.type = permit ? FWP_ACTION_PERMIT : FWP_ACTION_BLOCK;
        rule.weight.type = FWP_UINT8;
        rule.weight.uint8 = permit ? 12 : 1;
        rule.numFilterConditions = static_cast<UINT32>(conditions.size());
        rule.filterCondition = rows.data();
        UINT64 id = 0;
        if (!proceed(FwpmFilterAdd0(handle, &rule, nullptr, &id))) return;

        FWPM_FILTER0 *actual = nullptr;
        if (proceed(FwpmFilterGetById0(handle, id, &actual))) {
            bool correct = actual->providerKey && *actual->providerKey == provider &&
                actual->subLayerKey == sublayer && actual->layerKey == layer &&
                actual->flags == rule.flags && actual->action.type == rule.action.type &&
                actual->weight.type == rule.weight.type && actual->weight.uint8 == rule.weight.uint8 &&
                actual->numFilterConditions == rule.numFilterConditions;
            for (const auto &condition : conditions) {
                bool found = false;
                for (UINT32 j = 0; correct && j < actual->numFilterConditions; ++j)
                    found = found || equal(actual->filterCondition[j], condition);
                correct = correct && found;
            }
            if (!correct) error = ERROR_INVALID_DATA;
        }
        release(actual);
    }

    void owned_filters(bool erase, BOOL *found) {
        for (const auto &family : layers) {
            for (const auto *layer : {&family.connect, &family.accept, &family.transport,
                                      &family.packet, &family.forward}) {
                owned_at_layer(*layer, erase, found);
                if (error) return;
            }
        }
    }
    void owned_at_layer(const GUID &layer, bool erase, BOOL *found) {
        FWPM_FILTER_ENUM_TEMPLATE0 query{};
        query.providerKey = const_cast<GUID *>(&provider);
        query.layerKey = layer;
        query.flags = FWP_FILTER_ENUM_FLAG_INCLUDE_DISABLED;
        query.actionMask = 0xffffffffu;
        HANDLE enumeration = nullptr;
        if (error || !proceed(FwpmFilterCreateEnumHandle0(handle, &query, &enumeration))) return;
        FWPM_FILTER0 **rows = nullptr;
        UINT32 count = 0;
        do {
            if (!proceed(FwpmFilterEnum0(handle, enumeration, 32, &rows, &count))) break;
            for (UINT32 i = 0; i < count && !error; ++i) {
                const auto *r = rows[i];
                if (!r->providerKey || *r->providerKey != provider || r->subLayerKey != sublayer) {
                    error = ERROR_INVALID_DATA;
                    break;
                }
                if (found) *found = TRUE;
                if (erase) proceed(FwpmFilterDeleteById0(handle, r->filterId));
            }
            release(rows);
        } while (count == 32 && !error);
        release(rows);
        proceed(FwpmFilterDestroyEnumHandle0(handle, enumeration));
    }
    void discard_owner() {
        if (error) return;
        FWPM_PROVIDER0 *p = nullptr;
        auto code = FwpmProviderGetByKey0(handle, &provider, &p);
        if (code != static_cast<DWORD>(FWP_E_PROVIDER_NOT_FOUND) && proceed(code)) {
            const auto flags = p->flags & ~FWPM_PROVIDER_FLAG_DISABLED;
            if (flags != FWPM_PROVIDER_FLAG_PERSISTENT || p->serviceName ||
                    !p->displayData.name || wcscmp(p->displayData.name, label))
                error = ERROR_INVALID_DATA;
        }
        const bool has_provider = p != nullptr;
        release(p);
        if (error) return;
        FWPM_SUBLAYER0 *s = nullptr;
        code = FwpmSubLayerGetByKey0(handle, &sublayer, &s);
        if (code != static_cast<DWORD>(FWP_E_SUBLAYER_NOT_FOUND) && proceed(code)) {
            if (!has_provider || !s->providerKey || *s->providerKey != provider ||
                    s->flags != FWPM_SUBLAYER_FLAG_PERSISTENT || s->weight != 0xffff ||
                    !s->displayData.name || wcscmp(s->displayData.name, label))
                error = ERROR_INVALID_DATA;
        }
        const bool has_sublayer = s != nullptr;
        release(s);
        if (error || !has_provider) return;
        owned_filters(true, nullptr);
        if (has_sublayer && !error) proceed(FwpmSubLayerDeleteByKey0(handle, &sublayer));
        // Deleting an object with unknown dependents fails and rolls back everything.
        if (!error) proceed(FwpmProviderDeleteByKey0(handle, &provider));
    }

    void create_owner() {
        if (error) return;
        FWPM_PROVIDER0 p{};
        p.providerKey = provider;
        p.displayData.name = label;
        p.flags = FWPM_PROVIDER_FLAG_PERSISTENT;
        if (!proceed(FwpmProviderAdd0(handle, &p, nullptr))) return;

        FWPM_SUBLAYER0 s{};
        s.subLayerKey = sublayer;
        s.displayData.name = label;
        s.flags = FWPM_SUBLAYER_FLAG_PERSISTENT;
        s.providerKey = const_cast<GUID *>(&provider);
        s.weight = 0xffff;
        proceed(FwpmSubLayerAdd0(handle, &s, nullptr));
    }
};

void peer(Transaction &policy, const Layers &layer, Address &ip, UINT16 port, UINT8 protocol,
          FWP_BYTE_BLOB *id, bool mapped_only = false) {
    const auto transport = u8(FWPM_CONDITION_IP_PROTOCOL, protocol);
    const auto remote = u16(FWPM_CONDITION_IP_REMOTE_PORT, port);
    policy.filter(layer.connect, true, {app(id), ip.remote(), transport, remote});
    policy.filter(layer.accept, true, {app(id), ip.remote(), transport, remote});
    if (mapped_only) return;
    policy.filter(layer.transport, true, {ip.remote(), transport, remote});
    policy.filter(layer.packet, true, {ip.remote()});
}
void control(Transaction &policy, const Layers &layer, bool v6) {
    Address dhcp{};
    dhcp.load(v6 ? L"ff02::1:2" : L"255.255.255.255");
    auto udp = u8(FWPM_CONDITION_IP_PROTOCOL, IPPROTO_UDP);
    auto src = u16(FWPM_CONDITION_IP_LOCAL_PORT, v6 ? 546 : 68);
    auto dst = u16(FWPM_CONDITION_IP_REMOTE_PORT, v6 ? 547 : 67);
    for (const auto *point : {&layer.connect, &layer.transport})
        policy.filter(*point, true, {dhcp.remote(), udp, src, dst});
    policy.filter(layer.packet, true, {dhcp.remote()});

    if (!v6) {
        // DHCP offers arrive from the server's own address, not the broadcast address.
        policy.filter(layer.accept, true, {udp, src, dst});
        return;
    }
    // These prefixes are link scoped; no generic ICMP or multicast permit.
    FWP_V6_ADDR_AND_MASK link_local{{0xfe, 0x80}, 10};
    FWP_V6_ADDR_AND_MASK multicast{{0xff, 0x02}, 16};
    policy.filter(layer.accept, true, {prefix6(link_local), udp, src, dst});
    policy.filter(layer.accept, true, {
        prefix6(link_local), u8(FWPM_CONDITION_IP_PROTOCOL, IPPROTO_ICMPV6),
        u16(FWPM_CONDITION_IP_LOCAL_PORT, 134), u16(FWPM_CONDITION_IP_REMOTE_PORT, 0)});
    for (auto *prefix : {&link_local, &multicast}) {
        auto address = prefix6(*prefix);
        auto icmp = u8(FWPM_CONDITION_IP_PROTOCOL, IPPROTO_ICMPV6);
        for (auto type : {133, 135, 136}) {
            auto icmp_type = u16(FWPM_CONDITION_IP_LOCAL_PORT, static_cast<UINT16>(type));
            auto icmp_code = u16(FWPM_CONDITION_IP_REMOTE_PORT, 0);
            for (const auto *point : {&layer.connect, &layer.accept, &layer.transport})
                policy.filter(*point, true, {address, icmp, icmp_type, icmp_code});
        }
        policy.filter(layer.packet, true, {address});
    }
}
} // namespace
extern "C" __declspec(dllexport) DWORD WINAPI socksicle_wfp_present(BOOL *found) {
    *found = FALSE;
    Engine engine;
    if (auto status = engine.open()) return status;
    Transaction policy(engine.handle, true);
    policy.owned_filters(false, found);
    return policy.finish();
}
extern "C" __declspec(dllexport) DWORD WINAPI socksicle_wfp_remove() {
    Engine engine;
    if (auto status = engine.open()) return status;
    Transaction policy(engine.handle, false);
    policy.discard_owner();
    return policy.finish();
}
extern "C" __declspec(dllexport) DWORD WINAPI socksicle_wfp_apply(
        const wchar_t *ip, UINT16 port, UINT8 protocol, const wchar_t *exe,
        BOOL bootstrap, const wchar_t *tun_alias) {
    Address endpoint{};
    AppId engine_id, resolver_id;
    if (ip) {
        if (!endpoint.load(ip) || !port || !exe ||
                (protocol != IPPROTO_TCP && protocol != IPPROTO_UDP)) return ERROR_INVALID_PARAMETER;
        if (auto status = engine_id.load(exe)) return status;
    }
    Address resolver{};
    if (bootstrap) {
        wchar_t path[32768];
        DWORD size = GetModuleFileNameW(nullptr, path, ARRAYSIZE(path));
        if (!size) return GetLastError();
        if (size >= ARRAYSIZE(path)) return ERROR_INSUFFICIENT_BUFFER;
        if (auto status = resolver_id.load(path)) return status;
        resolver.load(L"1.1.1.1");
    }
    NET_LUID tun{};
    NET_IFINDEX interface_index = 0;
    if (tun_alias) {
        if (auto status = ConvertInterfaceAliasToLuid(tun_alias, &tun)) return status;
        MIB_IF_ROW2 adapter{};
        adapter.InterfaceLuid = tun;
        if (auto status = GetIfEntry2(&adapter)) return status;
        interface_index = adapter.InterfaceIndex;
        if (!tun.Value || !interface_index || adapter.Type != IF_TYPE_PROP_VIRTUAL ||
                adapter.MediaType != NdisMediumIP) return ERROR_INVALID_DATA;
    }

    Engine engine;
    if (auto status = engine.open()) return status;
    Transaction policy(engine.handle, false);
    policy.discard_owner();
    policy.create_owner();
    for (unsigned family = 0; family < 2; ++family) {
        const auto &layer = layers[family];
        for (const auto *point : {&layer.connect, &layer.accept, &layer.transport, &layer.packet}) {
            policy.filter(*point, true, {loopback()});
            policy.filter(*point, false);
        }
        // Forwarded traffic cannot bypass the local endpoint checks.
        policy.filter(layer.forward, false);
        if (tun.Value) {
            auto local = luid(FWPM_CONDITION_IP_LOCAL_INTERFACE, tun.Value);
            auto actual = u32(FWPM_CONDITION_INTERFACE_INDEX, interface_index);
            policy.filter(layer.connect, true, {local});
            policy.filter(layer.accept, true, {local});
            policy.filter(layer.transport, true, {local, actual});
            policy.filter(layer.packet, true, {local, actual});
        }
        control(policy, layer, family == 1);
    }
    if (engine_id.value) {
        peer(policy, layers[endpoint.v6], endpoint, port, protocol, engine_id.value);
        if (!endpoint.v6) {
            auto mapped = endpoint.mapped();
            peer(policy, layers[1], mapped, port, protocol, engine_id.value, true);
        }
    }
    if (resolver_id.value) {
        peer(policy, layers[0], resolver, 443, IPPROTO_TCP, resolver_id.value);
        auto mapped = resolver.mapped();
        peer(policy, layers[1], mapped, 443, IPPROTO_TCP, resolver_id.value, true);
    }
    return policy.finish();
}
