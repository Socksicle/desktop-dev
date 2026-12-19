# Graph Report - Socksicle  (2026-12-19)

## Corpus Check
- 198 files · ~194,538 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 2, .graphify-bak 1, .policy 1)

## Summary
- 4422 nodes · 11508 edges · 221 communities (120 shown, 101 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1048 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7b946cc3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- .is_expired
- start_linux_death_guard
- test_lan_proxy.py
- ConnectionManager
- server_identity
- ping.py
- pyside6_qtcore
- set_language
- server_list_panel.py
- Proxy Link Parsing
- message_box.py
- test_proc_guard.py
- Settings and Server Sorting
- os
- updater.py
- MessageBox
- AddRoutingRuleDialog
- RoundedWindow
- EditSubscriptionDialog
- KillSwitchManager
- server_model.py
- UpdateDialog
- FaviconResolver
- startup_utils.py
- test_xray_configs.py
- check_local_port
- ui_font
- screen_about.py
- Routing Profile Management
- Proxy Engine Lifecycle
- .start
- Tray and Overlay Widgets
- Color Picker
- singbox_config.py
- THP Subscription Processing
- test_smart_search.py
- RoutingExportDialog
- EngineType
- Test Workflow
- Server Row Rendering
- ._on_setting_value_changed
- subscription_store.py
- Sing-box Outbound Transports
- Release Workflow
- Routing Profile Controls
- _generate_config
- twinsock.py
- test_server_sort.py
- tr
- VLESS Links
- Floating Taskbar
- test_single_instance.py
- Routing Screen Persistence
- Clash Traffic Monitoring
- Floating Action Buttons
- Server Import Dialog
- SlideContainer
- Experimental Power Button
- test_subscription_fetch.py
- Native Startup Events
- Animated Radio Buttons
- ScreenMain
- TaskbarView
- Linux Installer
- Routing List Virtualization
- Dependabot Configuration
- Main Power Button
- Configuration Tag Badges
- Ping List Reordering
- Animated Copy Button
- subscription_fetch.py
- .apply_theme
- Multihop Selection
- Routing Import Dialog
- test_tun_recovery.py
- Toggle Switch Motion
- Tray Pause Tests
- Virtual Server Groups
- TunToggleBar
- Ping Animation Tests
- Profile Name Dialog
- Windows Job Objects
- SubscriptionManager
- pytest
- ProxyProtocol
- Telemetry Card
- Material Scroll Area
- OptionCard
- Server Filter Tabs
- ThemeSnapshotFade
- Shared Test Fixtures
- M3Theme
- test_about_update_check.py
- Connection Logs
- Desktop Features and Security
- test_clash_traffic.py
- test_shadowsocks_parser.py
- geo_utils.py
- test_screen_settings.py
- Tray Menu Tests
- Circular Avatar Cache
- logging
- install_native_handlers
- grant_tun_capabilities
- HubRow
- SlideDeck
- SignalBarsView
- qr_overlay_dialog.py
- test_routing.py
- CardActiveServer
- ExpressiveStack
- build_config
- Scrollbar Overlay
- linux_tun.py
- Third-party Licensing
- QColor
- Connection Thread Dispatch
- Ping Reorder Motion
- .auto_import_from_clipboard
- async_ping_server_job
- Desktop Engineering Guidelines
- Dashboard Screenshot
- geo_utils.py
- download_archive
- test_twinsock.py
- GroupReveal
- ServerListPanel
- is_linux
- _Socks5RateLimitedServer
- ThemeSwatchButton
- pytest
- socket
- Privacy and Subscriptions
- Windows OTA Updates
- write_config
- test_ctrl_r_refreshes_selected_subscription
- ._setup_ui
- About Screen Preview
- Settings Screen Preview
- test_twinsock.py
- LinuxPathTest
- _SmoothTile
- theme.py
- SingBoxDaemon
- SingBoxControlAPI
- test_clash_traffic_monitor_handles_closed_fp_attribute_error
- .test_capabilities_grant
- Wintun Permissions
- LegalDialog
- Connection Toggle Shortcut
- test_subscription_multinode.py
- _FakeProc
- _ArrowIcon
- BottomFadeOverlay
- Settings Card Spacing
- _QuicPingProtocol
- NoConsoleStreamTest
- AsyncBatchPingJob
- SharedFlowOrderTest
- Usage and Ping Icons
- Alert Icons
- Globe Icons
- Add plus sign
- Back arrow
- Dropdown triangle
- Upward triangle
- Close cross
- Copy overlapping sheets
- Delete trash bin
- Description document
- Discord logo
- GitHub Octocat silhouette
- Waiting hourglass
- Appearance palette
- Connection hierarchy
- Notification bell
- Routing arrows
- Subscription layers
- Tunnel entrance
- Angular launcher emblem
- Vertical overflow menu
- Help question circle
- Information circle
- Success check circle
- Edit pencil
- Pushpin Icon
- Power button
- Circular refresh arrows
- Minus icon
- Share icon
- Lightning bolt
- Cloud outline
- Faceted diamond
- Server stack
- Compass dial
- Network hub
- Closed padlock
- Rocket launch
- Transmitting satellite
- Shield outline
- Five-point star
- VPN key
- Servers layers tab
- Telegram paper plane
- Socksicle Package
- .test_port_availability_and_selection
- _StartOkEngine
- test_show_add_dialog_adds_server
- test_multinode_same_host_and_format_parsing
- TestControlAPI
- build_pre_match_rules
- test_pinned_connection_tcp_to_ip_tls_to_hostname
- get_m3_scrollbar_stylesheet
- test_tun_polkit_rule_guards_ppid
- SingleInstanceLockTest
- _auto_cleanup_ping_servers
- _SettingsComboBox
- _RawListener
- singbox_engine.py

## God Nodes (most connected - your core abstractions)
1. `tr()` - 295 edges
2. `M3Theme` - 161 edges
3. `Server` - 142 edges
4. `RoundedWindow` - 121 edges
5. `SettingsScreen` - 100 edges
6. `ProxyProtocol` - 97 edges
7. `MessageBox` - 90 edges
8. `ConnectionManager` - 89 edges
9. `SingBoxEngine` - 68 edges
10. `ServerListPanel` - 59 edges

## Surprising Connections (you probably didn't know these)
- `TestSingBoxHysteria2Config` --uses--> `SingBoxEngine`  [INFERRED]
  tests/test_hysteria2.py → utils/engines/singbox_engine.py
- `TestSingBoxHysteria2Config` --uses--> `ProxyProtocol`  [INFERRED]
  tests/test_hysteria2.py → utils/server_model.py
- `TestSingBoxHysteria2Config` --uses--> `Server`  [INFERRED]
  tests/test_hysteria2.py → utils/server_model.py
- `NeedsXrayBridgeTest` --uses--> `ProxyProtocol`  [INFERRED]
  tests/test_xray_bridge_auto.py → utils/server_model.py
- `NeedsXrayBridgeTest` --uses--> `Server`  [INFERRED]
  tests/test_xray_bridge_auto.py → utils/server_model.py

## Import Cycles
- 2-file cycle: `utils/routing_profiles.py -> utils/routing_rules.py -> utils/routing_profiles.py`

## Communities (221 total, 101 thin omitted)

### Community 1 - "start_linux_death_guard"
Cohesion: 0.09
Nodes (7): LinuxDeathGuardTest, launcher(), _qapp_available(), LinuxDeathGuard, _resolve_guard_cmd(), start_linux_death_guard(), stop_linux_death_guard()

### Community 2 - "test_lan_proxy.py"
Cohesion: 0.15
Nodes (14): _sample_server(), test_build_socks5_uri_and_password_generation(), test_lan_ip_discovery_filters_loopback_linklocal_and_tun(), test_lan_ip_discovery_prefers_default_route_ip(), test_singbox_and_xray_reject_invalid_lan_config(), test_singbox_lan_inbound_disabled_noauth_and_auth(), test_xray_lan_inbound_noauth_and_auth(), build_socks5_uri() (+6 more)

### Community 3 - "ConnectionManager"
Cohesion: 0.05
Nodes (25): ConnectionManagerApplySettingsTest, ConnectionManagerDisconnectTest, ConnectionManagerInitTest, ConnectionManagerPingTest, ConnectionManagerProbeTest, ConnectionManagerSwitchEngineTest, ConnectionManagerToggleSerializationTest, ConnectionManagerToggleTest (+17 more)

### Community 4 - "server_identity"
Cohesion: 0.13
Nodes (3): _PauseRequest, valid_multihop_pair(), server_identity()

### Community 5 - "ping.py"
Cohesion: 0.09
Nodes (25): test_async_direct_pings(), test_async_socks5_probes(), test_http_ping_handles_429_rate_limit(), test_http_probe_status_line_validation(), test_parse_ping_url_rejects_invalid_input(), test_parse_ping_url_variants(), test_ping_http_responses_and_failures(), test_ping_methods_and_dispatch() (+17 more)

### Community 6 - "pyside6_qtcore"
Cohesion: 0.05
Nodes (11): motion_on(), test_real_classic_page_and_group_transitions(), test_connecting_animation_and_status(), test_opening_search_keeps_main_page_scroll(), test_quit_app_hides_ui_immediately_and_cleans_up_off_thread(), test_shortcuts_registered_on_main_window(), fluid_easing(), motion_enabled() (+3 more)

### Community 7 - "set_language"
Cohesion: 0.06
Nodes (19): _format_signature(), _restore_language(), test_i18n_catalogs_integrity(), test_live_language_switch_retranslates_open_settings_and_navigation(), test_lookup_fallbacks_and_plural_rules(), _used_tr_keys(), test_expiry_display_distinguishes_unlimited_expired_and_partial_days(), test_bad_refresh_keeps_last_success_and_defers_next_retry() (+11 more)

### Community 8 - "server_list_panel.py"
Cohesion: 0.05
Nodes (6): ChevronView, ElidedLabel, GroupHeaderCard, _solid_icon(), create_or_update_group_card(), WidgetPool

### Community 9 - "Proxy Link Parsing"
Cohesion: 0.07
Nodes (27): _b64_encode(), _b64_encode_json(), TestFromLinkBackwardCompat, TestOptimizations, TestParseHysteria2Link, TestParseTrojanLink, TestParseTuicLink, TestParseVlessLink (+19 more)

### Community 10 - "message_box.py"
Cohesion: 0.05
Nodes (32): test_apply_hyprland_window_rules(), test_configure_main_window_floating(), test_configure_main_window_tiling(), test_default_window_size_scales_for_desktop_and_compact(), test_floating_desktops(), test_get_resize_edge(), test_hyprland_reload_restores_main_window_float(), test_override_env() (+24 more)

### Community 11 - "test_proc_guard.py"
Cohesion: 0.11
Nodes (7): EngineMetadataAndTargetTest, EngineIntegrationTest, _free_port(), importlib_rmtree(), MarkerTest, XrayEngineClassTest, XrayEngine

### Community 13 - "os"
Cohesion: 0.10
Nodes (21): CleanupTest, ProcessLivenessPlatformTest, _sleep_proc(), cleanup_stale_engines(), _is_zombie(), _kernel32(), _kill_process(), marker_path() (+13 more)

### Community 14 - "updater.py"
Cohesion: 0.09
Nodes (24): build_bundle(), main(), exact_version(), module_files(), parse_manifest(), runtime_id(), safe_child(), sha256_file() (+16 more)

### Community 15 - "MessageBox"
Cohesion: 0.06
Nodes (6): MessageBox, apply_button_style(), BadgeWidget, ButtonRole, _parse_badge_color(), StandardButton

### Community 16 - "AddRoutingRuleDialog"
Cohesion: 0.08
Nodes (7): test_add_routing_rule_dialog(), test_add_routing_rule_dialog_action_bar(), test_segmented_pill_bar(), test_segmented_pill_bar_rapid_clicks(), AddRoutingRuleDialog, _create_input(), SegmentedPillBar

### Community 17 - "RoundedWindow"
Cohesion: 0.06
Nodes (6): test_dashboard_has_no_summary_or_ip_even_with_saved_card_options(), test_experiment_gate_does_not_replace_saved_window_geometry(), test_experiment_hidden_at_start_even_if_saved(), test_sub_update_failed_modal_suppression(), test_main_window_server_sort_and_ping_finished(), RoundedWindow

### Community 18 - "EditSubscriptionDialog"
Cohesion: 0.07
Nodes (7): test_subscription_ui_and_management_flow(), EditSubscriptionDialog, _toggle_desc(), WavyLinearProgressBar, icon(), resolve_group_icon(), set_label_icon()

### Community 19 - "KillSwitchManager"
Cohesion: 0.08
Nodes (12): _NetshResult, test_clean_stale_linux_without_root_warns(), test_clean_stale_windows_without_admin(), test_killswitch_basics_and_admin_check(), test_killswitch_cleanup_and_encoding_safety(), test_killswitch_linux_nftables_lifecycle_and_rollback(), test_killswitch_windows_failure_safeties(), test_killswitch_windows_lifecycle_and_multinode() (+4 more)

### Community 20 - "server_model.py"
Cohesion: 0.08
Nodes (11): _make_window(), _qapp_available(), test_main_window_reentry_guards(), _qapp_available(), is_multihop_gesture(), app_icon(), pixmap(), set_button_icon() (+3 more)

### Community 21 - "UpdateDialog"
Cohesion: 0.09
Nodes (11): test_screen_about_full_flow(), test_update_dialog_falls_back_to_official_installer_on_verification_error(), test_update_dialog_prepares_helper_then_uses_normal_shutdown(), test_update_dialog_renders_markdown_and_screen_about_integration(), ScreenAbout, _DeltaDownloadJob, _DeltaDownloadWorker, _GitUpdateJob (+3 more)

### Community 22 - "FaviconResolver"
Cohesion: 0.04
Nodes (30): _qapp_available(), test_clean_rule_value(), test_clean_rule_value_query_and_fragment(), test_favicon_cache_dir_isolation_and_getattr(), test_favicon_resolver_offline(), test_favicon_resolver_privacy_rules(), test_favicon_resolver_thread_safety_signals(), test_favicon_safe_filename_windows_chars() (+22 more)

### Community 23 - "startup_utils.py"
Cohesion: 0.05
Nodes (27): _apply_platform_style(), main(), parse_args(), run_base_test(), _show_update_result(), CLIMinimizedTest, ExitCodeTest, _run_main() (+19 more)

### Community 24 - "test_xray_configs.py"
Cohesion: 0.10
Nodes (13): _FakeServer, _qapp_available(), XrayDnsAndProtocolTest, XrayFullConfigTest, XraySSAndTrojanConfigTest, XrayStreamSettingsTest, XrayVlessConfigTest, XrayVmessConfigTest (+5 more)

### Community 27 - "screen_about.py"
Cohesion: 0.12
Nodes (10): test_app_version_does_not_probe_cwd(), test_system_info_and_device_name_retrieval(), Contributor, get_real_core_engine(), get_real_hwid(), get_real_os_version(), _make_line_pixmap(), _rgba_css() (+2 more)

### Community 28 - "Routing Profile Management"
Cohesion: 0.12
Nodes (20): test_delete_routing_profile(), test_export_and_import_all_profiles_bundle(), test_export_and_import_single_profile(), test_list_and_get_active_profiles(), test_rename_routing_profile(), test_switch_routing_profile(), clone_routing_profile(), create_routing_profile() (+12 more)

### Community 29 - "Proxy Engine Lifecycle"
Cohesion: 0.06
Nodes (4): humanize_error(), ProxyEngine, _reserve_port(), humanize_error()

### Community 30 - ".start"
Cohesion: 0.07
Nodes (11): test_singbox_engine_get_clash_api_info(), ProxyEngineBaseTest, SecureConfigFileTest, test_linux_engine_starts_chain_with_both_nodes(), ConnectionFlowTest, _completed(), test_tun_conflict_hint_and_parsing(), SingBoxEngineBridgeLifecycleTest (+3 more)

### Community 32 - "Color Picker"
Cohesion: 0.07
Nodes (4): ColorPickerDialogTest, ColorPickerDialog, _HueBar, _SVPlane

### Community 33 - "singbox_config.py"
Cohesion: 0.06
Nodes (25): _chain_config(), pair(), test_config_has_no_direct_or_single_hop_route(), test_ip_entry_needs_no_direct_dns(), test_linux_tun_chain_uses_native_redirect_without_bypass(), test_unsupported_expired_or_same_endpoint_fails_before_build(), test_wake_reconnect_keeps_both_roles(), SingBoxDnsServerTest (+17 more)

### Community 34 - "THP Subscription Processing"
Cohesion: 0.08
Nodes (12): test_thp_async_probe_and_queue(), test_thp_dns_cache_and_single_flight(), test_thp_dns_timeout_does_not_poison_cache(), test_thp_probe_sync_scenarios(), test_thp_sort_key_order(), fake_probe(), parse_target_endpoint(), ProbeQuality (+4 more)

### Community 35 - "test_smart_search.py"
Cohesion: 0.15
Nodes (13): test_combined_filters(), test_filter_by_country(), test_filter_by_ping(), test_filter_by_protocol(), test_filter_offline(), test_free_text_search_remains_functional(), test_parse_search_query_empty(), test_parse_smart_filters() (+5 more)

### Community 37 - "EngineType"
Cohesion: 0.10
Nodes (15): EngineRegistryAndLookupTest, _qapp_available(), ResolveEngineRoutingTest, fake_check(), FindUsableBackendTest, CheckResult, EngineType, check_engine() (+7 more)

### Community 38 - "Test Workflow"
Cohesion: 0.06
Nodes (37): concurrency, cancel-in-progress, group, QT_QPA_PLATFORM, jobs, lint, test, permissions (+29 more)

### Community 39 - "Server Row Rendering"
Cohesion: 0.21
Nodes (3): test_settings_and_server_item_ping_display_modes(), test_lazy_timer_and_animation_allocation(), ServerItem

### Community 40 - "._on_setting_value_changed"
Cohesion: 0.18
Nodes (6): main_win(), _click_event(), test_engine_setting_selection_and_transitions(), test_header_tun_badge_lifecycle_and_sync(), main_win(), _reset()

### Community 41 - "subscription_store.py"
Cohesion: 0.15
Nodes (12): test_subscription_metadata_and_description(), _mock_resp(), format_subscription_error(), _safe_url_host(), _decode_maybe_base64(), _extract_description(), _extract_inbody_metadata(), _extract_metadata() (+4 more)

### Community 42 - "Sing-box Outbound Transports"
Cohesion: 0.07
Nodes (26): _qapp_available(), TestSingBoxHysteria2Config, _qapp_available(), SingBoxTransportTest, SingBoxTrojanConfigTest, SingBoxTuicConfigTest, SingBoxVmessConfigTest, _build_singbox_anytls_outbound() (+18 more)

### Community 43 - "Release Workflow"
Cohesion: 0.07
Nodes (31): name, runs-on, steps, name, runs-on, steps, jobs, build-linux (+23 more)

### Community 44 - "Routing Profile Controls"
Cohesion: 0.13
Nodes (9): _qapp_available(), test_routing_profile_bar_export_actions(), test_routing_profile_bar_import_action_invalid_json(), test_routing_profile_bar_import_action_success(), test_routing_profile_bar_initialization(), test_routing_profile_bar_new_profile_action(), test_format_routing_error(), RoutingProfileBar (+1 more)

### Community 45 - "_generate_config"
Cohesion: 0.10
Nodes (8): _FakeServer, SingBoxPortsConfigTest, SingBoxSelectorActiveServerTest, SingBoxSSConfigTest, SingBoxTunConfigTest, SingBoxTunnelOptionsTest, SingBoxVlessConfigTest, _generate_config()

### Community 46 - "twinsock.py"
Cohesion: 0.11
Nodes (20): test_vault_sealing_properties(), test_vault_tamper_and_legacy_handling(), _seal_subscription(), _b64url(), _b64url_decode(), decrypt_field(), decrypt_share_payload(), _derive_key_v3() (+12 more)

### Community 47 - "test_server_sort.py"
Cohesion: 0.27
Nodes (10): _make_server(), test_sort_servers_by_alphabet(), test_sort_servers_by_country(), test_sort_servers_by_ping(), test_sort_servers_by_ping_tie_breaker(), test_sort_servers_by_protocol(), test_sort_servers_default(), test_subscription_groups_not_mixed() (+2 more)

### Community 48 - "tr"
Cohesion: 0.09
Nodes (12): test_platform_elevation_and_killswitch_rules(), test_tun_linux_grant_capabilities_success_and_failure(), _qapp_available(), test_notification_manager_all_types_enabled(), test_notification_manager_individual_toggles(), test_notification_manager_master_disabled(), FailureDialogTest, NotificationManager (+4 more)

### Community 49 - "VLESS Links"
Cohesion: 0.14
Nodes (15): test_generate_singbox_vless_outbounds(), test_generate_xray_vless_outbounds(), test_parse_vless_variants_and_invalid_inputs(), test_round_trip_export_and_parse(), test_to_server_and_from_server_bridge(), _default_alpn(), effective_sni(), export_vless_url() (+7 more)

### Community 51 - "test_single_instance.py"
Cohesion: 0.09
Nodes (11): SingleInstanceLockTest, test_notify_nonexistent_server_fails_cleanly(), test_server_and_client_notification(), test_setup_single_instance_server_registers_about_to_quit(), test_setup_single_instance_server_without_qapp(), test_window_show_and_activate(), acquire_single_instance_lock(), get_single_instance_name() (+3 more)

### Community 52 - "Routing Screen Persistence"
Cohesion: 0.12
Nodes (9): test_migration_empty_settings(), test_migration_legacy_flat_config_to_default_profile(), test_routing_screen_rule_deletion_isolated(), RoutingScreenView, RoutingSectionHeader, ensure_routing_profiles(), get_profile_rules(), save_section_rules() (+1 more)

### Community 53 - "Clash Traffic Monitoring"
Cohesion: 0.09
Nodes (4): test_clash_traffic_monitor_handles_timeout_then_data(), test_clash_traffic_monitor_streams_and_stops(), on_traffic(), ClashTrafficMonitor

### Community 54 - "Floating Action Buttons"
Cohesion: 0.09
Nodes (4): FloatingAddButton, FloatingButton, FloatingSearchButton, _mix()

### Community 56 - "SlideContainer"
Cohesion: 0.19
Nodes (3): test_slide_container_sizing_and_transitions(), SlideContainer, _on_done()

### Community 58 - "test_subscription_fetch.py"
Cohesion: 0.08
Nodes (18): _sized_resp(), test_continue_imports_explicit_lan_subscription_once(), proceed(), respond(), test_http_consent_does_not_authorize_lan_dns_or_link_local(), test_http_consent_still_blocks_nonpublic_hosts(), test_http_import_requires_one_time_consent(), respond() (+10 more)

### Community 59 - "Native Startup Events"
Cohesion: 0.10
Nodes (7): _make_msg(), __new__(), test_tray_and_power_native_filters(), LinuxDBusPowerNetworkFilter, _register_taskbar_created_message(), _subscribe_dbus_signal(), TrayAndPowerFilter

### Community 60 - "Animated Radio Buttons"
Cohesion: 0.12
Nodes (3): AnimatedRadioButton, _get_shared_fonts(), role_colors()

### Community 61 - "ScreenMain"
Cohesion: 0.16
Nodes (3): test_conditional_badge_tracks_status_without_empty_space(), test_screen_main_split_view_and_live_retranslate(), ScreenMain

### Community 62 - "TaskbarView"
Cohesion: 0.16
Nodes (4): test_reduced_motion_classic_controls(), test_keyboard_nav_and_search_respect_reduced_motion(), test_ctrl_f_search_toggle_and_focus(), TaskbarView

### Community 63 - "Linux Installer"
Cohesion: 0.23
Nodes (21): choose_variant(), die(), download(), human_size(), info(), install_app(), install_source(), installed_variant() (+13 more)

### Community 64 - "Routing List Virtualization"
Cohesion: 0.19
Nodes (8): _make_rules(), test_virtualizer_apply_theme(), test_virtualizer_empty_list(), test_virtualizer_interactions_and_events(), test_virtualizer_large_list_slicing_and_geometry(), test_virtualizer_row_recycling_and_pool(), test_virtualizer_small_list_no_spacers(), RoutingVirtualizer

### Community 65 - "Dependabot Configuration"
Cohesion: 0.09
Nodes (21): patterns, prefix, prefix-development, default-days, actions, python-minor-patch, patterns, update-types (+13 more)

### Community 68 - "Ping List Reordering"
Cohesion: 0.15
Nodes (3): PingReorder, _Row, row_identity()

### Community 70 - "subscription_fetch.py"
Cohesion: 0.08
Nodes (17): test_is_cross_origin(), test_read_limited_body_chunked(), test_resolve_public_ip_literal_and_private(), _BlockedSubscription, _create_ssl_context(), _effective_port(), _is_cross_origin(), open_safe_request() (+9 more)

### Community 71 - ".apply_theme"
Cohesion: 0.15
Nodes (3): test_settings_screen_card_routing_theme(), test_settings_screen_routing_section(), test_settings_screen_sort_combo()

### Community 72 - "Multihop Selection"
Cohesion: 0.18
Nodes (17): item_by_key(), node(), test_alt_click_selects_and_clears_without_touching_live_connection(), test_alt_on_ping_animation_surface_does_not_dispatch_ordinary_click(), test_alt_x_clears_prepared_pair(), test_configure_shortcut_is_gone_and_status_badge_is_not_an_action(), test_connect_rechecks_both_hops_for_xray_bridge(), test_draft_dialog_does_not_offer_live_connection_swap() (+9 more)

### Community 73 - "Routing Import Dialog"
Cohesion: 0.10
Nodes (4): test_routing_import_dialog_text_and_file(), get_file_dialog_style(), prepare_file_dialog_theme(), RoutingImportDialog

### Community 74 - "test_tun_recovery.py"
Cohesion: 0.14
Nodes (7): _conflict_manager(), _qapp_available(), _StubEngine, test_tun_conflict_retry_lifecycle(), test_wait_for_tun_adapter_gone_scenarios(), tun_adapter_present(), wait_for_tun_adapter_gone()

### Community 75 - "Toggle Switch Motion"
Cohesion: 0.11
Nodes (3): test_switch_handles_rapid_second_click(), AnimatedToggleSwitch, _lerp_color()

### Community 76 - "Tray Pause Tests"
Cohesion: 0.11
Nodes (4): pause_context(), test_kill_switch_blocks_pause_and_never_touches_rules(), test_tray_pause_uses_exact_active_server_even_if_other_row_selected(), test_unavailable_target_cancels_pause_without_changing_servers()

### Community 78 - "TunToggleBar"
Cohesion: 0.08
Nodes (4): _qapp_available(), test_header_buttons_emit(), HeaderBar, TunToggleBar

### Community 79 - "Ping Animation Tests"
Cohesion: 0.16
Nodes (5): _FakeBatchJob, _srv(), test_panel_ping_all_flow_and_hidden_row(), __init__(), test_ping_result_matches_by_identity_across_rebind()

### Community 81 - "Windows Job Objects"
Cohesion: 0.18
Nodes (7): WinJobTest, assign_process_to_job(), get_engine_job_object(), _get_kernel32(), _IO_COUNTERS, _JOBOBJECT_BASIC_LIMIT_INFORMATION, _JOBOBJECT_EXTENDED_LIMIT_INFORMATION

### Community 82 - "SubscriptionManager"
Cohesion: 0.09
Nodes (14): _link(), test_subscription_add_remote_title_and_deduplication(), test_subscription_update_remote_title_and_custom_overrides(), test_subscription_import_drops_insecure_flag(), test_subscription_pinned_cert_does_not_disable_singbox_tls(), test_seal_unseal_graceful_on_token_error(), test_subscription_fetch_and_manager_errors(), _drop_untrusted_insecure() (+6 more)

### Community 83 - "pytest"
Cohesion: 0.12
Nodes (21): test_windows_transaction_keeps_or_restores_correct_files(), wait_for(), _fake_runtime(), _synthetic_release(), test_bad_manifest_or_file_does_not_leave_staging(), test_confirmed_byte_ranges_are_bounded_and_reassembled(), opened(), test_download_and_stage_delta_rejects_bad_archive_sha256() (+13 more)

### Community 84 - "ProxyProtocol"
Cohesion: 0.07
Nodes (36): test_singbox_tun_custom_dns(), test_xray_custom_dns(), test_xray_rejects_dot_dns(), TestHysteria2LinkParser, TestServerModelRoundTrip, test_singbox_config_includes_routing_rules(), test_save_manual_servers_atomic(), test_save_manual_servers_failure_preserves_original() (+28 more)

### Community 89 - "ThemeSnapshotFade"
Cohesion: 0.13
Nodes (4): apply_theme_tokens(), theme_tokens(), ThemeSnapshotFade, clear_cache()

### Community 90 - "Shared Test Fixtures"
Cohesion: 0.14
Nodes (8): _disable_sub_auto_update(), _drain_qt_threadpool(), _forbid_privileged_commands(), guarded(), _isolate_app_config_dir(), main_win(), _mock_system_tray_and_elevation(), qapp()

### Community 91 - "M3Theme"
Cohesion: 0.05
Nodes (13): test_expanding_large_middle_group_keeps_rows_in_order(), test_shared_fonts_across_animated_radio_buttons(), M3ThemeTest, test_async_rapid_selection_commits_last_color(), test_one_style_pass_per_latest_palette_only(), test_custom_seed_resolution(), test_matugen_import_harmonization_and_status_tokens(), XDGPortalThemeTest (+5 more)

### Community 92 - "test_about_update_check.py"
Cohesion: 0.18
Nodes (11): _release_response(), test_about_button_checks_selected_channel(), _make_fake_resp(), test_fetch_latest_release_parses_markdown_and_assets(), test_stable_rejects_prerelease_and_cross_repository_assets(), test_update_channel_urls_and_settings_combo(), _UpdateCheckJob, fetch_latest_release() (+3 more)

### Community 94 - "Desktop Features and Security"
Cohesion: 0.19
Nodes (13): MPL-2.0, Local profile data, LAN Proxy Gateway, Local SOCKS5 and HTTP proxy, Material 3, Routing profiles, Socksicle на русском, Socksicle Desktop (+5 more)

### Community 95 - "test_clash_traffic.py"
Cohesion: 0.20
Nodes (7): _app(), test_format_speed_units(), test_screen_main_traffic_widget_setting_toggle(), test_screen_main_traffic_widget_visibility_and_position(), test_traffic_speed_widget_updates_and_resets(), TrafficSpeedWidget, format_speed()

### Community 96 - "test_shadowsocks_parser.py"
Cohesion: 0.18
Nodes (10): _b64_encode(), _make_aead2022_link(), _make_legacy_link(), _make_sip002_link(), test_sip008_json_parsing_and_security(), test_ss_parser_plugins_and_decoding(), decode_ss_link(), _parse_plugin() (+2 more)

### Community 97 - "geo_utils.py"
Cohesion: 0.29
Nodes (7): FakeSocket, _response(), test_parser_reads_valid_responses(), test_parser_rejects_errors_and_malformed_input(), test_parser_sets_socket_timeout(), test_parser_trims_body_to_content_length(), _read_http_response()

### Community 98 - "test_screen_settings.py"
Cohesion: 0.12
Nodes (11): test_settings_screen_lan_section_and_qr_dialog(), test_settings_screen_notifications_hub_and_navigation(), test_settings_screen_notifications_toggles_and_live_values(), test_appearance_scale_control_persists_value(), test_appearance_section_theme_spec_and_swatches(), test_connection_section_engine_and_dns_combos(), test_settings_architecture_lazy_build_and_option_keys(), test_subscription_section_and_user_agent_presets() (+3 more)

### Community 99 - "Tray Menu Tests"
Cohesion: 0.13
Nodes (7): _menu_texts(), _walk(), _qapp_available(), test_collapse_toggle_does_not_rebuild_tray_menu(), test_subscription_update_rebuilds_tray_menu(), test_tray_connect_to_unknown_server_is_noop(), test_tray_disconnect_action_requests_disconnect()

### Community 101 - "logging"
Cohesion: 0.16
Nodes (3): _resolve_ip(), _resolve_ips(), restart_source_app()

### Community 102 - "install_native_handlers"
Cohesion: 0.17
Nodes (4): test_excepthook_and_sigint_handlers(), install_excepthook(), install_native_handlers(), setup_sigint_handler()

### Community 103 - "grant_tun_capabilities"
Cohesion: 0.06
Nodes (33): test_check_tun_capabilities(), test_files_match(), test_get_log_dir_is_inside_config_dir_on_linux(), test_grant_tun_capabilities_and_polkit(), test_grant_tun_capabilities_copies_from_read_only_appimage(), test_grant_tun_capabilities_syncs_from_appdir_when_passed_config_path(), test_grant_tun_capabilities_updates_when_sha256_differs_same_size(), test_grant_tun_capabilities_windows_missing_statvfs() (+25 more)

### Community 107 - "qr_overlay_dialog.py"
Cohesion: 0.22
Nodes (5): _build_qr_overlay_dialog(), mousePressEvent(), paintEvent(), _qr_image(), show_server_qr_dialog()

### Community 108 - "test_routing.py"
Cohesion: 0.08
Nodes (27): test_routing_screen_view_with_profile_bar_integration(), test_create_and_clone_routing_profile(), test_get_profile_rules(), test_save_and_load_routing_rules_active_profile_sync(), test_build_singbox_rules(), test_build_xray_rules(), test_export_routing_payload(), test_export_routing_rules_file() (+19 more)

### Community 111 - "build_config"
Cohesion: 0.27
Nodes (4): TestBuildConfig, build_config(), build_tun_inbound(), local_rule_sets()

### Community 113 - "linux_tun.py"
Cohesion: 0.22
Nodes (5): find_free_api_port(), grant_tun_capabilities(), has_tun_capabilities(), new_api_secret(), _which()

### Community 114 - "Third-party Licensing"
Cohesion: 0.22
Nodes (10): GPL-3.0, Material Design Symbols, MIT License, PySide6 and Qt 6, Third-party licenses, Лицензии стороннего ПО, Acceptable use, Terms of service (+2 more)

### Community 115 - "QColor"
Cohesion: 0.10
Nodes (9): _coerce_seed(), get_portal_accent_color(), _harmonize_hue(), _parse_portal_accent_color(), _piecewise_value(), read_portal_setting(), _rotated_hue(), _sanitize_degrees() (+1 more)

### Community 116 - "Connection Thread Dispatch"
Cohesion: 0.14
Nodes (4): test_connection_dispatch_and_threading_contract(), _PauseJob, _ShutdownJob, _ToggleJob

### Community 117 - "Ping Reorder Motion"
Cohesion: 0.40
Nodes (7): prepare(), respond(), test_actually_reorders_and_click_tracks_painted_row(), test_keyboard_and_results_pending_choose_current_row(), test_offscreen_reorder_keeps_active_widgets(), test_reduced_motion_and_non_ping_sort(), test_virtualized_scroll_and_filter_interrupt()

### Community 118 - ".auto_import_from_clipboard"
Cohesion: 0.20
Nodes (4): test_ctrl_v_auto_import_empty_clipboard(), test_ctrl_v_auto_import_valid_server(), test_ctrl_v_inside_line_edit_performs_paste_without_import(), test_ctrl_v_switches_to_main_tab_when_on_settings()

### Community 119 - "async_ping_server_job"
Cohesion: 0.13
Nodes (10): test_async_hysteria2_falls_back_to_tcp_when_quic_fails(), _run(), test_async_ping_all_checks_proxy_ready_once_per_batch(), test_async_ping_all_direct_by_default_ignores_socks5(), test_async_ping_jobs_and_batch(), test_async_ping_server_job_bounded_by_eff_timeout(), async_ping_all(), _ping_one() (+2 more)

### Community 120 - "Desktop Engineering Guidelines"
Cohesion: 0.25
Nodes (6): Desktop engineering rules, Graphify code navigation, Proxy DNS routing, Contributing, Offscreen Qt tests, HTTPS subscriptions

### Community 121 - "Dashboard Screenshot"
Cohesion: 0.22
Nodes (9): Search magnifier, Speedometer dial, World map globe, Speed gauge, Home tab, Disconnected proxy and TUN switch, Server protocol and latency, Socksicle server list (+1 more)

### Community 122 - "geo_utils.py"
Cohesion: 0.15
Nodes (11): clean_server_name_and_emoji(), detect_flag(), _drain_trailers(), extract_name_and_emoji(), fetch_ip_info_via_proxy(), get_flag_emoji(), _read_chunked_body(), _recv_exact() (+3 more)

### Community 123 - "download_archive"
Cohesion: 0.46
Nodes (7): _copy_body(), download_archive(), advance(), content_length(), fetch(), opened(), sequential()

### Community 124 - "test_twinsock.py"
Cohesion: 0.31
Nodes (5): _ss_link(), test_share_token_edge_cases_and_tampering(), test_share_token_roundtrips_and_bundles(), vault_env(), decrypt_share()

### Community 126 - "ServerListPanel"
Cohesion: 0.07
Nodes (11): _qapp_available(), test_grouped_search_filters_each_group_once(), test_server_row_reuses_text_without_country_tiles(), test_virtual_rows_across_collapsed_headers_and_middle_expansion(), test_virtualization_ping_result_updates_when_scrolled_into_view(), test_virtualization_rebinds_only_rows_entering_the_window(), track(), test_virtualization_scrolling_updates_visible_window() (+3 more)

### Community 127 - "is_linux"
Cohesion: 0.32
Nodes (4): test_autostart_lifecycle_cross_platform(), get_autostart_desktop_path(), is_autostart_enabled(), set_autostart()

### Community 130 - "pytest"
Cohesion: 0.08
Nodes (15): test_base_test_exit_status_and_no_real_startup(), windows_host(), test_get_singbox_version_no_binary(), test_get_singbox_version_parses_stdout(), test_get_singbox_version_unknown_on_failure(), test_is_singbox_version_supported(), test_parse_singbox_version_invalid(), test_parse_singbox_version_supported_formats() (+7 more)

### Community 132 - "Privacy and Subscriptions"
Cohesion: 0.29
Nodes (7): External subscription updates, Local installation ID, Network traffic no-logs policy, Privacy policy, Voluntary diagnostic sharing, Политика конфиденциальности, Independent subscription providers

### Community 133 - "Windows OTA Updates"
Cohesion: 0.29
Nodes (4): Update rollback, utils.ota_bundle, Windows modular OTA, GitHub Releases

### Community 134 - "write_config"
Cohesion: 0.24
Nodes (3): TestDaemon, TestWriteConfig, write_config()

### Community 135 - "test_ctrl_r_refreshes_selected_subscription"
Cohesion: 0.29
Nodes (3): test_ctrl_r_refreshes_selected_subscription(), test_ctrl_r_suppressed_when_focus_in_line_edit(), test_ctrl_r_when_no_subscriptions()

### Community 137 - "About Screen Preview"
Cohesion: 0.33
Nodes (6): About information tab, Device and core versions, Socksicle About screen, Support logs, TwinSock key for tws3 links, Purple Socksicle emblem

### Community 138 - "Settings Screen Preview"
Cohesion: 0.33
Nodes (6): Settings gear tab, Appearance and notifications, Connection and routing, Ping and subscription settings, Socksicle settings screen, Tunnel and LAN proxy

### Community 139 - "test_twinsock.py"
Cohesion: 0.16
Nodes (6): test_export_import_and_file_safety(), test_save_settings_is_atomic_and_handles_oserror(), test_share_key_generation_and_persistence(), test_subscription_and_secret_fields_sealing(), ServerManager, export_payload()

### Community 142 - "theme.py"
Cohesion: 0.07
Nodes (33): test_amoled_palette_is_pure_monochrome(), test_dislike_analyzer(), test_dominant_color_extraction(), test_hct_blue_seed_keeps_its_hue_in_palette(), test_hct_matches_material_reference(), test_hct_to_rgb_gamut_and_round_trip(), test_yellow_and_gold_seed_preserves_chroma(), _exit_palette() (+25 more)

### Community 143 - "SingBoxDaemon"
Cohesion: 0.14
Nodes (3): _checked_port(), LinuxTunError, SingBoxDaemon

### Community 146 - ".test_capabilities_grant"
Cohesion: 0.33
Nodes (3): _make_getcap_output(), fake_run(), TestCapabilities

### Community 147 - "Wintun Permissions"
Cohesion: 0.40
Nodes (5): Wintun License, TUN permissions, Linux Polkit authorization, System-wide TUN, Wintun

### Community 149 - "LegalDialog"
Cohesion: 0.16
Nodes (3): format_legal_html(), LegalDialog, _LegalTextEdit

### Community 151 - "test_subscription_multinode.py"
Cohesion: 0.06
Nodes (13): _capture_req_urlopen(), _finish_subscription_batch(), _header(), _refusing_open(), mock_open(), _stub_public_dns(), test_http_client_exceptions_handled_gracefully(), test_installation_id_and_hwid_headers() (+5 more)

### Community 158 - "AsyncBatchPingJob"
Cohesion: 0.14
Nodes (4): _Socks5TestServer, test_async_batch_ping_job_execution_and_options(), test_async_ping_server_job_silent_socks_bounded_by_single_timeout(), AsyncBatchPingJob

### Community 207 - ".test_port_availability_and_selection"
Cohesion: 0.18
Nodes (4): FreePortTest, pick_free_port(), port_available(), wait_for_port_available()

### Community 208 - "_StartOkEngine"
Cohesion: 0.12
Nodes (6): main_win(), _qapp_available(), _StartOkEngine, test_connect_disconnect_updates_the_ui(), test_killswitch_async_execution_and_reporting(), test_killswitch_async_race_conditions()

### Community 221 - "_RawListener"
Cohesion: 0.25
Nodes (3): _RawListener, test_async_direct_http_ping_headers_and_failure(), _run()

### Community 226 - "singbox_engine.py"
Cohesion: 0.05
Nodes (21): EngineBinaryDiscoveryAndUsabilityTest, EngineTypeTest, _magic_for_this_platform(), _make_file(), PdeathsigAndProcessLifecycleTest, _qapp_available(), SingBoxEngineTunCapabilitiesTest, _qapp_available() (+13 more)

## Knowledge Gaps
- **83 isolated node(s):** `socksicle`, `Material Design Symbols`, `MIT License`, `PySide6 and Qt 6`, `Acceptable use` (+78 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1538 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **101 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tr()` connect `tr` to `ConnectionManager`, `server_identity`, `ping.py`, `pyside6_qtcore`, `set_language`, `server_list_panel.py`, `Proxy Link Parsing`, `message_box.py`, `test_proc_guard.py`, `Settings and Server Sorting`, `MessageBox`, `AddRoutingRuleDialog`, `RoundedWindow`, `EditSubscriptionDialog`, `KillSwitchManager`, `server_model.py`, `UpdateDialog`, `FaviconResolver`, `startup_utils.py`, `screen_about.py`, `Routing Profile Management`, `Proxy Engine Lifecycle`, `.start`, `Tray and Overlay Widgets`, `Color Picker`, `singbox_config.py`, `RoutingExportDialog`, `EngineType`, `Server Row Rendering`, `subscription_store.py`, `Routing Profile Controls`, `_generate_config`, `Floating Taskbar`, `Routing Screen Persistence`, `Floating Action Buttons`, `Server Import Dialog`, `test_subscription_fetch.py`, `Animated Radio Buttons`, `ScreenMain`, `subscription_fetch.py`, `.apply_theme`, `Multihop Selection`, `Routing Import Dialog`, `TunToggleBar`, `Profile Name Dialog`, `SubscriptionManager`, `ProxyProtocol`, `Telemetry Card`, `Server Filter Tabs`, `ThemeSnapshotFade`, `test_about_update_check.py`, `Connection Logs`, `test_screen_settings.py`, `logging`, `grant_tun_capabilities`, `HubRow`, `qr_overlay_dialog.py`, `test_routing.py`, `CardActiveServer`, `ServerListPanel`, `ThemeSwatchButton`, `._setup_ui`, `test_twinsock.py`, `.apply_theme`, `test_subscription_multinode.py`, `_StartOkEngine`, `singbox_engine.py`?**
  _High betweenness centrality (0.201) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `M3Theme` (e.g. with `ColorPickerDialogTest` and `M3ThemeTest`) actually correct?**
  _`M3Theme` has 12 INFERRED edges - model-reasoned connections that need verification._
- **What connects `socksicle`, `Material Design Symbols`, `MIT License` to the rest of the system?**
  _83 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `start_linux_death_guard` be split into smaller, more focused modules?**
  _Cohesion score 0.08906882591093117 - nodes in this community are weakly interconnected._
- **Why does `M3Theme` connect `M3Theme` to `test_lan_proxy.py`, `pyside6_qtcore`, `message_box.py`, `Settings and Server Sorting`, `AddRoutingRuleDialog`, `EditSubscriptionDialog`, `server_model.py`, `UpdateDialog`, `FaviconResolver`, `startup_utils.py`, `screen_about.py`, `Routing Profile Management`, `Tray and Overlay Widgets`, `Color Picker`, `singbox_config.py`, `THP Subscription Processing`, `RoutingExportDialog`, `Server Row Rendering`, `Routing Profile Controls`, `test_server_sort.py`, `tr`, `Routing Screen Persistence`, `Server Import Dialog`, `Experimental Power Button`, `ScreenMain`, `TaskbarView`, `Routing List Virtualization`, `.apply_theme`, `Multihop Selection`, `Routing Import Dialog`, `TunToggleBar`, `Ping Animation Tests`, `Profile Name Dialog`, `pytest`, `Shared Test Fixtures`, `test_about_update_check.py`, `test_clash_traffic.py`, `test_screen_settings.py`, `test_routing.py`, `QColor`, `test_twinsock.py`, `ServerListPanel`, `ThemeSwatchButton`, `theme.py`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `Server` (e.g. with `ResolveEngineRoutingTest` and `TestHysteria2LinkParser`) actually correct?**
  _`Server` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_lan_proxy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14855072463768115 - nodes in this community are weakly interconnected._