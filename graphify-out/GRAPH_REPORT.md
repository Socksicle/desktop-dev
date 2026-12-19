# Graph Report - Socksicle  (2026-12-19)

## Corpus Check
- 198 files · ~193,504 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 2, .graphify-bak 1, .policy 1)

## Summary
- 4400 nodes · 11469 edges · 201 communities (113 shown, 88 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1067 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7c627258`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Server
- start_linux_death_guard
- subscription_fetch.py
- Connection Manager Settings
- Sing-box Engine Configuration
- ping.py
- Animation and Stylesheets
- set_language
- GroupHeaderCard
- Proxy Link Parsing
- message_box.py
- geo_utils.py
- Settings and Server Sorting
- Process Guard Cleanup
- updater.py
- MessageBox
- Routing Rule Editor
- Main Window Dashboard
- EditSubscriptionDialog
- Network Kill Switch
- Virtual Server Lists
- test_engines.py
- test_routing.py
- startup_utils.py
- Xray Engine Configuration
- TUN Connection Handling
- ScreenAbout
- screen_about.py
- Routing Profile Management
- Proxy Engine Lifecycle
- test_screen_settings.py
- Tray and Overlay Widgets
- Color Picker
- Sing-box Multihop Chains
- THP Subscription Processing
- test_smart_search.py
- RoutingExportDialog
- xray_engine.py
- Test Workflow
- Server Row Rendering
- Header TUN Controls
- test_single_instance.py
- Sing-box Outbound Transports
- Release Workflow
- Routing Profile Controls
- _generate_config
- TwinSock Cryptography
- .get_button_style
- Desktop Notifications
- VLESS Links
- Floating Taskbar
- Routing Application Icons
- Routing Screen Persistence
- Clash Traffic Monitoring
- Floating Action Buttons
- Server Import Dialog
- SlideContainer
- Experimental Power Button
- ChevronView
- Native Startup Events
- Animated Radio Buttons
- Dashboard Traffic and Multihop
- get_favicon_cache_dir
- Linux Installer
- Routing List Virtualization
- Dependabot Configuration
- Main Power Button
- Configuration Tag Badges
- Ping List Reordering
- Animated Copy Button
- subscription_store.py
- HubRow
- Multihop Selection
- Routing Import Dialog
- Traffic Speed Display
- Toggle Switch Motion
- Tray Pause Tests
- Virtual Server Groups
- common.py
- Ping Animation Tests
- Profile Name Dialog
- Windows Job Objects
- Subscription Management
- ._on_setting_value_changed
- TwinSock Profile Tests
- Telemetry Card
- Material Scroll Area
- Settings Option Cards
- Server Filter Tabs
- Theme Palette Transitions
- Shared Test Fixtures
- singbox_engine.py
- theme.py
- Connection Logs
- Desktop Features and Security
- WavyLinearProgressBar
- test_shadowsocks_parser.py
- Subscription Failure Tests
- M3Theme
- Tray Menu Tests
- Circular Avatar Cache
- Animated Screen Stack
- app_icon
- platform_utils.py
- pytest
- connection_manager.py
- Subscription Refresh Tests
- Animated Avatar
- Settings Combo Box
- .import_from_text
- _AsyncProbeJob
- Settings Persistence
- Scrollbar Overlay
- Linux Clash Control
- Third-party Licensing
- Connection Thread Dispatch
- Ping Reorder Motion
- unittest
- Subscription Redirect Headers
- Desktop Engineering Guidelines
- Dashboard Screenshot
- _Socks5TestServer
- Server Group Reveal
- _AccentCard
- test_clash_traffic_monitor_handles_closed_fp_attribute_error
- Pinned Subscription Connections
- XrayEngine
- _Socks5RateLimitedServer
- ._build_appearance
- tr
- subprocess
- Privacy and Subscriptions
- Windows OTA Updates
- test_tun_recovery.py
- Hardware ID Field
- About Screen Preview
- Settings Screen Preview
- server_model.py
- async_ping_server_job
- TCP Test Listener
- test_ping.py
- Traffic Direction Arrows
- Wintun Permissions
- Server Dialog Tests
- Connection Toggle Shortcut
- test_subscription_multinode.py
- Settings Card Spacing
- CardActiveServer
- .test_port_availability_and_selection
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
- rgb_to_hct
- ElidedLabel
- _SmoothTile
- thp.py

## God Nodes (most connected - your core abstractions)
1. `tr()` - 288 edges
2. `M3Theme` - 160 edges
3. `Server` - 141 edges
4. `RoundedWindow` - 122 edges
5. `ProxyProtocol` - 106 edges
6. `SettingsScreen` - 101 edges
7. `ConnectionManager` - 90 edges
8. `MessageBox` - 88 edges
9. `SingBoxEngine` - 68 edges
10. `ServerListPanel` - 66 edges

## Surprising Connections (you probably didn't know these)
- `RoundedWindow` --uses--> `ConnectionManager`  [INFERRED]
  ui/main_window.py → utils/connection_manager.py
- `EngineRegistryAndLookupTest` --uses--> `SingBoxEngine`  [INFERRED]
  tests/test_engine_manager.py → utils/engines/singbox_engine.py
- `EngineBinaryDiscoveryAndUsabilityTest` --uses--> `SingBoxEngine`  [INFERRED]
  tests/test_engines.py → utils/engines/singbox_engine.py
- `EngineMetadataAndTargetTest` --uses--> `SingBoxEngine`  [INFERRED]
  tests/test_engines.py → utils/engines/singbox_engine.py
- `TestSingBoxHysteria2Config` --uses--> `SingBoxEngine`  [INFERRED]
  tests/test_hysteria2.py → utils/engines/singbox_engine.py

## Import Cycles
- 2-file cycle: `utils/routing_profiles.py -> utils/routing_rules.py -> utils/routing_profiles.py`

## Communities (201 total, 88 thin omitted)

### Community 0 - "Server"
Cohesion: 0.07
Nodes (25): test_singbox_tun_custom_dns(), test_xray_custom_dns(), test_xray_rejects_dot_dns(), TestHysteria2LinkParser, TestSingBoxHysteria2Config, TestServerModelRoundTrip, test_singbox_config_includes_routing_rules(), test_save_manual_servers_atomic() (+17 more)

### Community 1 - "start_linux_death_guard"
Cohesion: 0.11
Nodes (7): LinuxDeathGuardTest, launcher(), _qapp_available(), LinuxDeathGuard, _resolve_guard_cmd(), start_linux_death_guard(), stop_linux_death_guard()

### Community 2 - "subscription_fetch.py"
Cohesion: 0.13
Nodes (12): test_is_cross_origin(), _BlockedSubscription, _create_ssl_context(), _effective_port(), _is_cross_origin(), open_safe_request(), _PinnedHTTPSHandler, read_limited_body() (+4 more)

### Community 3 - "Connection Manager Settings"
Cohesion: 0.06
Nodes (23): test_connect_disconnect_updates_the_ui(), ConnectionManagerApplySettingsTest, ConnectionManagerDisconnectTest, ConnectionManagerInitTest, ConnectionManagerPingTest, ConnectionManagerProbeTest, ConnectionManagerSwitchEngineTest, ConnectionManagerToggleSerializationTest (+15 more)

### Community 4 - "Sing-box Engine Configuration"
Cohesion: 0.06
Nodes (12): test_singbox_engine_get_clash_api_info(), PdeathsigAndProcessLifecycleTest, ProxyEngineBaseTest, SecureConfigFileTest, SingBoxEngineTunCapabilitiesTest, test_linux_engine_starts_chain_with_both_nodes(), ConnectionFlowTest, test_tun_conflict_hint_and_parsing() (+4 more)

### Community 5 - "ping.py"
Cohesion: 0.10
Nodes (16): test_async_direct_pings(), test_async_socks5_probes(), async_direct_http_ping(), async_direct_quic_ping(), async_direct_tcp_ping(), async_http_ping_via_socks5_once(), _run_probe(), async_socks5_proxy_ready() (+8 more)

### Community 6 - "Animation and Stylesheets"
Cohesion: 0.06
Nodes (9): motion_on(), test_real_classic_page_and_group_transitions(), fluid_easing(), motion_enabled(), is_multihop_gesture(), create_or_update_group_card(), set_role(), set_button_icon() (+1 more)

### Community 7 - "set_language"
Cohesion: 0.07
Nodes (20): _format_signature(), _restore_language(), test_i18n_catalogs_integrity(), test_live_language_switch_retranslates_open_settings_and_navigation(), test_lookup_fallbacks_and_plural_rules(), test_expiry_display_distinguishes_unlimited_expired_and_partial_days(), test_bad_refresh_keeps_last_success_and_defers_next_retry(), test_failed_status_elides_and_is_keyboard_accessible() (+12 more)

### Community 8 - "GroupHeaderCard"
Cohesion: 0.09
Nodes (3): GroupHeaderCard, _solid_icon(), WidgetPool

### Community 9 - "Proxy Link Parsing"
Cohesion: 0.06
Nodes (28): _qapp_available(), _b64_encode(), _b64_encode_json(), TestFromLinkBackwardCompat, TestOptimizations, TestParseHysteria2Link, TestParseTrojanLink, TestParseTuicLink (+20 more)

### Community 10 - "message_box.py"
Cohesion: 0.04
Nodes (36): test_apply_hyprland_window_rules(), test_configure_main_window_floating(), test_configure_main_window_tiling(), test_default_window_size_scales_for_desktop_and_compact(), test_floating_desktops(), test_get_resize_edge(), test_hyprland_reload_restores_main_window_float(), test_override_env() (+28 more)

### Community 11 - "geo_utils.py"
Cohesion: 0.16
Nodes (14): FakeSocket, _response(), test_parser_reads_valid_responses(), test_parser_rejects_errors_and_malformed_input(), test_parser_sets_socket_timeout(), test_parser_trims_body_to_content_length(), _drain_trailers(), fetch_ip_info_via_proxy() (+6 more)

### Community 12 - "Settings and Server Sorting"
Cohesion: 0.07
Nodes (6): test_settings_screen_notifications_hub_and_navigation(), test_settings_screen_card_routing_theme(), test_settings_screen_routing_section(), test_settings_screen_hub_layout_navigation_and_live_values(), test_settings_screen_sort_combo(), SettingsScreen

### Community 13 - "Process Guard Cleanup"
Cohesion: 0.08
Nodes (24): CleanupTest, _free_port(), importlib_rmtree(), MarkerTest, ProcessLivenessPlatformTest, _sleep_proc(), cleanup_stale_engines(), _is_zombie() (+16 more)

### Community 14 - "updater.py"
Cohesion: 0.08
Nodes (34): _used_tr_keys(), test_update_channel_urls_and_settings_combo(), build_bundle(), main(), exact_version(), module_files(), parse_manifest(), runtime_id() (+26 more)

### Community 15 - "MessageBox"
Cohesion: 0.05
Nodes (10): MessageBox, apply_button_style(), BadgeWidget, ButtonRole, get_card_stylesheet(), get_icon_style(), Icon, _parse_badge_color() (+2 more)

### Community 16 - "Routing Rule Editor"
Cohesion: 0.08
Nodes (7): test_add_routing_rule_dialog(), test_add_routing_rule_dialog_action_bar(), test_segmented_pill_bar(), test_segmented_pill_bar_rapid_clicks(), AddRoutingRuleDialog, _create_input(), SegmentedPillBar

### Community 17 - "Main Window Dashboard"
Cohesion: 0.07
Nodes (7): test_dashboard_has_no_summary_or_ip_even_with_saved_card_options(), test_experiment_gate_does_not_replace_saved_window_geometry(), test_sub_update_failed_modal_suppression(), test_ctrl_r_refreshes_selected_subscription(), test_ctrl_r_suppressed_when_focus_in_line_edit(), test_window_show_and_activate(), RoundedWindow

### Community 19 - "Network Kill Switch"
Cohesion: 0.08
Nodes (14): _NetshResult, test_clean_stale_linux_without_root_warns(), test_clean_stale_windows_without_admin(), test_killswitch_basics_and_admin_check(), test_killswitch_cleanup_and_encoding_safety(), test_killswitch_linux_nftables_lifecycle_and_rollback(), test_killswitch_windows_failure_safeties(), test_killswitch_windows_lifecycle_and_multinode() (+6 more)

### Community 20 - "Virtual Server Lists"
Cohesion: 0.08
Nodes (11): test_virtual_row_roles_survive_scrolling_reorder_and_retheme(), _qapp_available(), test_grouped_search_filters_each_group_once(), test_server_row_reuses_text_without_country_tiles(), test_virtualization_ping_result_updates_when_scrolled_into_view(), test_virtualization_rebinds_only_rows_entering_the_window(), track(), test_virtualization_scrolling_updates_visible_window() (+3 more)

### Community 21 - "test_engines.py"
Cohesion: 0.11
Nodes (11): CheckLocalPortTest, EngineBinaryDiscoveryAndUsabilityTest, EngineMetadataAndTargetTest, EngineTypeTest, _magic_for_this_platform(), _make_file(), _qapp_available(), check_local_port() (+3 more)

### Community 22 - "test_routing.py"
Cohesion: 0.08
Nodes (33): test_create_and_clone_routing_profile(), test_get_profile_rules(), test_save_and_load_routing_rules_active_profile_sync(), _qapp_available(), test_build_singbox_rules(), test_build_xray_rules(), test_clean_rule_value(), test_clean_rule_value_query_and_fragment() (+25 more)

### Community 23 - "startup_utils.py"
Cohesion: 0.03
Nodes (38): _apply_platform_style(), main(), parse_args(), _show_update_result(), CLIMinimizedTest, ExitCodeTest, LinuxPathTest, NoConsoleStreamTest (+30 more)

### Community 24 - "Xray Engine Configuration"
Cohesion: 0.06
Nodes (28): _sample_server(), test_build_socks5_uri_and_password_generation(), test_lan_ip_discovery_filters_loopback_linklocal_and_tun(), test_lan_ip_discovery_prefers_default_route_ip(), test_singbox_and_xray_reject_invalid_lan_config(), test_singbox_lan_inbound_disabled_noauth_and_auth(), test_xray_lan_inbound_noauth_and_auth(), _FakeServer (+20 more)

### Community 25 - "TUN Connection Handling"
Cohesion: 0.11
Nodes (5): test_platform_elevation_and_killswitch_rules(), _PauseRequest, valid_multihop_pair(), server_identity(), show_singbox_outdated()

### Community 26 - "ScreenAbout"
Cohesion: 0.06
Nodes (17): run_base_test(), _release_response(), test_about_button_checks_selected_channel(), test_screen_about_full_flow(), test_update_dialog_falls_back_to_official_installer_on_verification_error(), test_update_dialog_prepares_helper_then_uses_normal_shutdown(), test_update_dialog_renders_markdown_and_screen_about_integration(), _make_line_pixmap() (+9 more)

### Community 27 - "screen_about.py"
Cohesion: 0.07
Nodes (12): test_app_version_does_not_probe_cwd(), test_system_info_and_device_name_retrieval(), format_legal_html(), LegalDialog, _LegalTextEdit, load_legal_text(), Contributor, get_real_core_engine() (+4 more)

### Community 28 - "Routing Profile Management"
Cohesion: 0.11
Nodes (25): test_delete_routing_profile(), test_export_and_import_all_profiles_bundle(), test_export_and_import_single_profile(), test_list_and_get_active_profiles(), test_migration_empty_settings(), test_migration_legacy_flat_config_to_default_profile(), test_rename_routing_profile(), test_switch_routing_profile() (+17 more)

### Community 30 - "test_screen_settings.py"
Cohesion: 0.15
Nodes (9): test_settings_screen_lan_section_and_qr_dialog(), test_settings_screen_notifications_toggles_and_live_values(), _qapp_available(), test_appearance_scale_control_persists_value(), test_appearance_section_theme_spec_and_swatches(), test_connection_section_engine_and_dns_combos(), test_settings_architecture_lazy_build_and_option_keys(), test_subscription_section_and_user_agent_presets() (+1 more)

### Community 32 - "Color Picker"
Cohesion: 0.07
Nodes (4): ColorPickerDialogTest, ColorPickerDialog, _HueBar, _SVPlane

### Community 33 - "Sing-box Multihop Chains"
Cohesion: 0.07
Nodes (22): _chain_config(), pair(), test_config_has_no_direct_or_single_hop_route(), test_ip_entry_needs_no_direct_dns(), test_linux_tun_chain_uses_native_redirect_without_bypass(), test_unsupported_expired_or_same_endpoint_fails_before_build(), test_wake_reconnect_keeps_both_roles(), SingBoxDnsServerTest (+14 more)

### Community 34 - "THP Subscription Processing"
Cohesion: 0.10
Nodes (10): test_thp_async_probe_and_queue(), test_thp_dns_cache_and_single_flight(), test_thp_dns_timeout_does_not_poison_cache(), test_thp_sort_key_order(), fake_probe(), parse_target_endpoint(), Thp, _worker() (+2 more)

### Community 35 - "test_smart_search.py"
Cohesion: 0.12
Nodes (15): sample_servers(), test_combined_filters(), test_filter_by_country(), test_filter_by_ping(), test_filter_by_protocol(), test_filter_offline(), test_free_text_search_remains_functional(), test_parse_search_query_empty() (+7 more)

### Community 37 - "xray_engine.py"
Cohesion: 0.08
Nodes (18): EngineRegistryAndLookupTest, _qapp_available(), ResolveEngineRoutingTest, fake_check(), FindUsableBackendTest, CheckResult, EngineType, check_engine() (+10 more)

### Community 38 - "Test Workflow"
Cohesion: 0.06
Nodes (37): concurrency, cancel-in-progress, group, QT_QPA_PLATFORM, jobs, lint, test, permissions (+29 more)

### Community 39 - "Server Row Rendering"
Cohesion: 0.17
Nodes (3): test_settings_and_server_item_ping_display_modes(), test_lazy_timer_and_animation_allocation(), ServerItem

### Community 40 - "Header TUN Controls"
Cohesion: 0.08
Nodes (5): main_win(), _qapp_available(), test_header_buttons_emit(), HeaderBar, TunToggleBar

### Community 41 - "test_single_instance.py"
Cohesion: 0.18
Nodes (5): test_server_and_client_notification(), test_setup_single_instance_server_registers_about_to_quit(), test_setup_single_instance_server_without_qapp(), setup_single_instance_server(), SingleInstanceServer

### Community 42 - "Sing-box Outbound Transports"
Cohesion: 0.09
Nodes (24): _qapp_available(), SingBoxTransportTest, SingBoxTrojanConfigTest, SingBoxVlessConfigTest, SingBoxVmessConfigTest, _build_singbox_anytls_outbound(), _build_singbox_http_outbound(), _build_singbox_hysteria2_outbound() (+16 more)

### Community 43 - "Release Workflow"
Cohesion: 0.07
Nodes (31): name, runs-on, steps, name, runs-on, steps, jobs, build-linux (+23 more)

### Community 44 - "Routing Profile Controls"
Cohesion: 0.10
Nodes (10): _qapp_available(), test_routing_import_dialog_text_and_file(), test_routing_profile_bar_export_actions(), test_routing_profile_bar_import_action_invalid_json(), test_routing_profile_bar_import_action_success(), test_routing_profile_bar_initialization(), test_routing_profile_bar_new_profile_action(), test_format_routing_error() (+2 more)

### Community 45 - "_generate_config"
Cohesion: 0.10
Nodes (8): _FakeServer, SingBoxPortsConfigTest, SingBoxSelectorActiveServerTest, SingBoxSSConfigTest, SingBoxTuicConfigTest, SingBoxTunConfigTest, SingBoxTunnelOptionsTest, _generate_config()

### Community 46 - "TwinSock Cryptography"
Cohesion: 0.12
Nodes (18): test_vault_sealing_properties(), test_vault_tamper_and_legacy_handling(), _seal_subscription(), _b64url(), _b64url_decode(), decrypt_field(), _derive_key_v3(), detokenize() (+10 more)

### Community 48 - "Desktop Notifications"
Cohesion: 0.16
Nodes (7): _qapp_available(), test_notification_manager_all_types_enabled(), test_notification_manager_individual_toggles(), test_notification_manager_master_disabled(), test_ctrl_r_when_no_subscriptions(), NotificationManager, NotificationType

### Community 49 - "VLESS Links"
Cohesion: 0.14
Nodes (15): test_generate_singbox_vless_outbounds(), test_generate_xray_vless_outbounds(), test_parse_vless_variants_and_invalid_inputs(), test_round_trip_export_and_parse(), test_to_server_and_from_server_bridge(), _default_alpn(), effective_sni(), export_vless_url() (+7 more)

### Community 50 - "Floating Taskbar"
Cohesion: 0.08
Nodes (5): spatial_easing(), TaskbarCapsule, pixmap(), svg_file(), _tinted_svg()

### Community 51 - "Routing Application Icons"
Cohesion: 0.07
Nodes (14): test_favicon_resolver_offline(), test_favicon_resolver_privacy_rules(), test_favicon_resolver_thread_safety_signals(), test_favicon_safe_filename_windows_chars(), test_render_squircle_pixmap(), test_squircle_icon_widget(), _color_alpha(), RoutingRuleRow (+6 more)

### Community 52 - "Routing Screen Persistence"
Cohesion: 0.14
Nodes (6): test_routing_screen_view_with_profile_bar_integration(), test_routing_screen_empty_state_and_theme(), test_routing_screen_rule_deletion_isolated(), RoutingScreenView, get_profile_rules(), save_section_rules()

### Community 53 - "Clash Traffic Monitoring"
Cohesion: 0.09
Nodes (4): test_clash_traffic_monitor_handles_timeout_then_data(), test_clash_traffic_monitor_streams_and_stops(), on_traffic(), ClashTrafficMonitor

### Community 54 - "Floating Action Buttons"
Cohesion: 0.07
Nodes (6): test_keyboard_nav_and_search_respect_reduced_motion(), FloatingAddButton, FloatingButton, FloatingSearchButton, _mix(), TaskbarView

### Community 56 - "SlideContainer"
Cohesion: 0.10
Nodes (4): test_slide_container_sizing_and_transitions(), SlideContainer, _on_done(), SlideDeck

### Community 59 - "Native Startup Events"
Cohesion: 0.13
Nodes (5): _make_msg(), __new__(), test_tray_and_power_native_filters(), LinuxDBusPowerNetworkFilter, _subscribe_dbus_signal()

### Community 60 - "Animated Radio Buttons"
Cohesion: 0.10
Nodes (3): AnimatedRadioButton, _get_shared_fonts(), role_colors()

### Community 62 - "get_favicon_cache_dir"
Cohesion: 0.12
Nodes (7): test_favicon_cache_dir_isolation_and_getattr(), test_favicon_worker_ssrf_and_limits(), _FaviconFetchWorker, get_favicon_cache_dir(), __getattr__(), _parse_desktop_file(), _WorkerSignals

### Community 63 - "Linux Installer"
Cohesion: 0.23
Nodes (21): choose_variant(), die(), download(), human_size(), info(), install_app(), install_source(), installed_variant() (+13 more)

### Community 64 - "Routing List Virtualization"
Cohesion: 0.19
Nodes (8): _make_rules(), test_virtualizer_apply_theme(), test_virtualizer_empty_list(), test_virtualizer_interactions_and_events(), test_virtualizer_large_list_slicing_and_geometry(), test_virtualizer_row_recycling_and_pool(), test_virtualizer_small_list_no_spacers(), RoutingVirtualizer

### Community 65 - "Dependabot Configuration"
Cohesion: 0.09
Nodes (21): patterns, prefix, prefix-development, default-days, actions, python-minor-patch, patterns, update-types (+13 more)

### Community 66 - "Main Power Button"
Cohesion: 0.15
Nodes (4): test_power_click_cancel_and_hide(), test_reduced_motion_classic_controls(), test_experiment_hidden_at_start_even_if_saved(), HeroPowerButton

### Community 68 - "Ping List Reordering"
Cohesion: 0.15
Nodes (3): PingReorder, _Row, row_identity()

### Community 70 - "subscription_store.py"
Cohesion: 0.11
Nodes (15): test_subscription_metadata_and_description(), _mock_resp(), test_installation_id_and_hwid_headers(), new_api_secret(), format_subscription_error(), _safe_url_host(), _decode_maybe_base64(), _extract_description() (+7 more)

### Community 72 - "Multihop Selection"
Cohesion: 0.22
Nodes (13): item_by_key(), node(), test_alt_click_selects_and_clears_without_touching_live_connection(), test_alt_on_ping_animation_surface_does_not_dispatch_ordinary_click(), test_configure_shortcut_is_gone_and_status_badge_is_not_an_action(), test_draft_dialog_does_not_offer_live_connection_swap(), test_experiments_controls_multihop(), test_keyboard_dialog_can_apply_prefilled_pair_without_connecting() (+5 more)

### Community 73 - "Routing Import Dialog"
Cohesion: 0.11
Nodes (3): get_file_dialog_style(), prepare_file_dialog_theme(), RoutingImportDialog

### Community 74 - "Traffic Speed Display"
Cohesion: 0.14
Nodes (7): _app(), test_format_speed_units(), test_screen_main_traffic_widget_setting_toggle(), test_screen_main_traffic_widget_visibility_and_position(), test_traffic_speed_widget_updates_and_resets(), TrafficSpeedWidget, format_speed()

### Community 75 - "Toggle Switch Motion"
Cohesion: 0.11
Nodes (3): test_switch_handles_rapid_second_click(), AnimatedToggleSwitch, _lerp_color()

### Community 76 - "Tray Pause Tests"
Cohesion: 0.12
Nodes (4): pause_context(), test_kill_switch_blocks_pause_and_never_touches_rules(), test_tray_pause_uses_exact_active_server_even_if_other_row_selected(), test_unavailable_target_cancels_pause_without_changing_servers()

### Community 78 - "common.py"
Cohesion: 0.19
Nodes (6): _binary_name(), _check_usable(), _find_binary(), _local_bin_subdir(), _binary_name(), _binary_name()

### Community 79 - "Ping Animation Tests"
Cohesion: 0.15
Nodes (8): _FakeBatchJob, _make_window(), _qapp_available(), _srv(), test_main_window_reentry_guards(), test_panel_ping_all_flow_and_hidden_row(), __init__(), test_ping_result_matches_by_identity_across_rebind()

### Community 81 - "Windows Job Objects"
Cohesion: 0.15
Nodes (7): WinJobTest, assign_process_to_job(), get_engine_job_object(), _get_kernel32(), _IO_COUNTERS, _JOBOBJECT_BASIC_LIMIT_INFORMATION, _JOBOBJECT_EXTENDED_LIMIT_INFORMATION

### Community 82 - "Subscription Management"
Cohesion: 0.11
Nodes (12): _link(), test_subscription_add_remote_title_and_deduplication(), test_subscription_update_remote_title_and_custom_overrides(), test_subscription_import_drops_insecure_flag(), test_subscription_pinned_cert_does_not_disable_singbox_tls(), test_seal_unseal_graceful_on_token_error(), test_subscription_ui_and_management_flow(), SubscriptionManager (+4 more)

### Community 83 - "._on_setting_value_changed"
Cohesion: 0.18
Nodes (3): _click_event(), test_engine_setting_selection_and_transitions(), test_header_tun_badge_lifecycle_and_sync()

### Community 84 - "TwinSock Profile Tests"
Cohesion: 0.18
Nodes (7): _ss_link(), test_add_server_dialog_hints_tws3(), test_export_import_and_file_safety(), test_subscription_and_secret_fields_sealing(), vault_env(), import_payload(), _reset()

### Community 86 - "Material Scroll Area"
Cohesion: 0.14
Nodes (3): apply_m3_scrollbar(), get_m3_scrollbar_stylesheet(), M3ScrollArea

### Community 89 - "Theme Palette Transitions"
Cohesion: 0.08
Nodes (6): BottomFadeOverlay, build_app_stylesheet(), apply_theme_tokens(), theme_tokens(), ThemeSnapshotFade, clear_cache()

### Community 90 - "Shared Test Fixtures"
Cohesion: 0.14
Nodes (8): _disable_sub_auto_update(), _drain_qt_threadpool(), _forbid_privileged_commands(), guarded(), _isolate_app_config_dir(), main_win(), _mock_system_tray_and_elevation(), qapp()

### Community 91 - "singbox_engine.py"
Cohesion: 0.05
Nodes (20): test_get_singbox_version_no_binary(), test_get_singbox_version_parses_stdout(), test_get_singbox_version_unknown_on_failure(), test_is_singbox_version_supported(), test_parse_singbox_version_invalid(), test_parse_singbox_version_supported_formats(), _FakeProc, _qapp_available() (+12 more)

### Community 92 - "theme.py"
Cohesion: 0.07
Nodes (18): test_dominant_color_extraction(), _calculate_image_colorfulness(), _coerce_seed(), _detect_linux_wallpaper_path(), _extract_dominant_color_from_image(), get_linux_wallpaper_accent_color(), get_portal_accent_color(), _get_preferred_scheme_type() (+10 more)

### Community 94 - "Desktop Features and Security"
Cohesion: 0.19
Nodes (13): MPL-2.0, Local profile data, LAN Proxy Gateway, Local SOCKS5 and HTTP proxy, Material 3, Routing profiles, Socksicle на русском, Socksicle Desktop (+5 more)

### Community 96 - "test_shadowsocks_parser.py"
Cohesion: 0.10
Nodes (22): _b64_encode(), _make_aead2022_link(), _make_legacy_link(), _make_sip002_link(), test_server_model_formats_and_serialization(), test_sip008_json_parsing_and_security(), test_ss_parser_plugins_and_decoding(), test_anytls_link_parsing_roundtrip_and_singbox_outbound() (+14 more)

### Community 97 - "Subscription Failure Tests"
Cohesion: 0.13
Nodes (5): _header(), _refusing_open(), mock_open(), test_subscription_manager_sends_stable_installation_hwid(), test_subscription_oversize_and_dns_errors()

### Community 98 - "M3Theme"
Cohesion: 0.06
Nodes (17): test_shared_fonts_across_animated_radio_buttons(), M3ThemeTest, test_async_rapid_selection_commits_last_color(), test_one_style_pass_per_latest_palette_only(), test_amoled_palette_is_pure_monochrome(), test_custom_seed_resolution(), test_hct_blue_seed_keeps_its_hue_in_palette(), test_hct_matches_material_reference() (+9 more)

### Community 99 - "Tray Menu Tests"
Cohesion: 0.13
Nodes (8): main_win(), _menu_texts(), _walk(), _qapp_available(), test_collapse_toggle_does_not_rebuild_tray_menu(), test_subscription_update_rebuilds_tray_menu(), test_tray_connect_to_unknown_server_is_noop(), test_tray_disconnect_action_requests_disconnect()

### Community 100 - "Circular Avatar Cache"
Cohesion: 0.12
Nodes (3): _AvatarFetchJob, CircularAvatarView, _UpdateCheckJob

### Community 103 - "platform_utils.py"
Cohesion: 0.05
Nodes (35): test_check_tun_capabilities(), test_files_match(), test_get_log_dir_is_inside_config_dir_on_linux(), test_grant_tun_capabilities_and_polkit(), test_grant_tun_capabilities_copies_from_read_only_appimage(), test_grant_tun_capabilities_syncs_from_appdir_when_passed_config_path(), test_grant_tun_capabilities_updates_when_sha256_differs_same_size(), test_grant_tun_capabilities_windows_missing_statvfs() (+27 more)

### Community 104 - "pytest"
Cohesion: 0.08
Nodes (31): test_windows_transaction_keeps_or_restores_correct_files(), wait_for(), windows_host(), _fake_runtime(), _make_fake_resp(), _synthetic_release(), test_bad_manifest_or_file_does_not_leave_staging(), test_confirmed_byte_ranges_are_bounded_and_reassembled() (+23 more)

### Community 105 - "connection_manager.py"
Cohesion: 0.19
Nodes (3): main_win(), _qapp_available(), test_killswitch_async_race_conditions()

### Community 106 - "Subscription Refresh Tests"
Cohesion: 0.18
Nodes (4): test_subscription_fetch_and_manager_errors(), test_subscription_ssrf_and_ip_validation(), _drop_untrusted_insecure(), get_last_fetch_error()

### Community 109 - ".import_from_text"
Cohesion: 0.24
Nodes (5): test_share_token_edge_cases_and_tampering(), test_share_token_roundtrips_and_bundles(), decrypt_share(), decrypt_share_payload(), encrypt_share()

### Community 110 - "_AsyncProbeJob"
Cohesion: 0.10
Nodes (5): _StartOkEngine, test_killswitch_async_execution_and_reporting(), test_chain_readiness_checks_end_to_end(), _AsyncProbeJob, _WorkerJob

### Community 111 - "Settings Persistence"
Cohesion: 0.23
Nodes (4): test_save_settings_is_atomic_and_handles_oserror(), test_share_key_generation_and_persistence(), ServerManager, export_payload()

### Community 114 - "Third-party Licensing"
Cohesion: 0.22
Nodes (10): GPL-3.0, Material Design Symbols, MIT License, PySide6 and Qt 6, Third-party licenses, Лицензии стороннего ПО, Acceptable use, Terms of service (+2 more)

### Community 116 - "Connection Thread Dispatch"
Cohesion: 0.12
Nodes (4): test_connection_dispatch_and_threading_contract(), _PauseJob, _ShutdownJob, _ToggleJob

### Community 117 - "Ping Reorder Motion"
Cohesion: 0.40
Nodes (7): prepare(), respond(), test_actually_reorders_and_click_tracks_painted_row(), test_keyboard_and_results_pending_choose_current_row(), test_offscreen_reorder_keeps_active_widgets(), test_reduced_motion_and_non_ping_sort(), test_virtualized_scroll_and_filter_interrupt()

### Community 118 - "unittest"
Cohesion: 0.08
Nodes (9): test_connecting_animation_and_status(), test_opening_search_keeps_main_page_scroll(), test_quit_app_hides_ui_immediately_and_cleans_up_off_thread(), test_ctrl_f_search_toggle_and_focus(), test_ctrl_v_auto_import_empty_clipboard(), test_ctrl_v_auto_import_valid_server(), test_ctrl_v_inside_line_edit_performs_paste_without_import(), test_ctrl_v_switches_to_main_tab_when_on_settings() (+1 more)

### Community 119 - "Subscription Redirect Headers"
Cohesion: 0.09
Nodes (12): _sized_resp(), test_read_limited_body_chunked(), test_read_limited_body_slowloris_timeout(), test_redirect_cross_origin_strips_xhwid(), test_redirect_hop_count_capped(), test_redirect_same_origin_preserves_xhwid(), test_redirect_to_private_blocked(), fake_getaddrinfo() (+4 more)

### Community 120 - "Desktop Engineering Guidelines"
Cohesion: 0.25
Nodes (6): Desktop engineering rules, Graphify code navigation, Proxy DNS routing, Contributing, Offscreen Qt tests, HTTPS subscriptions

### Community 121 - "Dashboard Screenshot"
Cohesion: 0.22
Nodes (9): Search magnifier, Speedometer dial, World map globe, Speed gauge, Home tab, Disconnected proxy and TUN switch, Server protocol and latency, Socksicle server list (+1 more)

### Community 122 - "_Socks5TestServer"
Cohesion: 0.14
Nodes (4): _Socks5TestServer, test_async_batch_ping_job_execution_and_options(), test_async_ping_server_job_silent_socks_bounded_by_single_timeout(), AsyncBatchPingJob

### Community 127 - "XrayEngine"
Cohesion: 0.15
Nodes (5): EngineIntegrationTest, XrayEngineClassTest, _check_usable(), _find_binary(), XrayEngine

### Community 130 - "tr"
Cohesion: 0.09
Nodes (4): test_tun_linux_grant_capabilities_success_and_failure(), FailureDialogTest, tr(), icon()

### Community 131 - "subprocess"
Cohesion: 0.05
Nodes (21): _make_getcap_output(), fake_run(), TestBuildConfig, TestCapabilities, TestDaemon, TestPreMatchRules, TestWriteConfig, test_base_test_exit_status_and_no_real_startup() (+13 more)

### Community 132 - "Privacy and Subscriptions"
Cohesion: 0.29
Nodes (7): External subscription updates, Local installation ID, Network traffic no-logs policy, Privacy policy, Voluntary diagnostic sharing, Политика конфиденциальности, Independent subscription providers

### Community 133 - "Windows OTA Updates"
Cohesion: 0.29
Nodes (4): Update rollback, utils.ota_bundle, Windows modular OTA, GitHub Releases

### Community 135 - "test_tun_recovery.py"
Cohesion: 0.15
Nodes (7): _completed(), _conflict_manager(), _qapp_available(), _StubEngine, test_tun_conflict_retry_lifecycle(), test_wait_for_tun_adapter_gone_scenarios(), wait_for_tun_adapter_gone()

### Community 137 - "About Screen Preview"
Cohesion: 0.33
Nodes (6): About information tab, Device and core versions, Socksicle About screen, Support logs, TwinSock key for tws3 links, Purple Socksicle emblem

### Community 138 - "Settings Screen Preview"
Cohesion: 0.33
Nodes (6): Settings gear tab, Appearance and notifications, Connection and routing, Ping and subscription settings, Socksicle settings screen, Tunnel and LAN proxy

### Community 139 - "server_model.py"
Cohesion: 0.14
Nodes (15): _make_server(), test_main_window_server_sort_and_ping_finished(), test_sort_servers_by_alphabet(), test_sort_servers_by_country(), test_sort_servers_by_ping(), test_sort_servers_by_ping_tie_breaker(), test_sort_servers_by_protocol(), test_sort_servers_default() (+7 more)

### Community 140 - "async_ping_server_job"
Cohesion: 0.13
Nodes (10): test_async_hysteria2_falls_back_to_tcp_when_quic_fails(), _run(), test_async_ping_all_checks_proxy_ready_once_per_batch(), test_async_ping_all_direct_by_default_ignores_socks5(), test_async_ping_jobs_and_batch(), test_async_ping_server_job_bounded_by_eff_timeout(), async_ping_all(), _ping_one() (+2 more)

### Community 142 - "TCP Test Listener"
Cohesion: 0.25
Nodes (3): _RawListener, test_async_direct_http_ping_headers_and_failure(), _run()

### Community 143 - "test_ping.py"
Cohesion: 0.14
Nodes (13): _auto_cleanup_ping_servers(), test_http_ping_handles_429_rate_limit(), test_http_probe_status_line_validation(), test_parse_ping_url_rejects_invalid_input(), test_parse_ping_url_variants(), test_ping_http_responses_and_failures(), test_ping_methods_and_dispatch(), http_ping_via_socks5_once() (+5 more)

### Community 147 - "Wintun Permissions"
Cohesion: 0.40
Nodes (5): Wintun License, TUN permissions, Linux Polkit authorization, System-wide TUN, Wintun

### Community 151 - "test_subscription_multinode.py"
Cohesion: 0.09
Nodes (7): _capture_req_urlopen(), _finish_subscription_batch(), _stub_public_dns(), test_http_client_exceptions_handled_gracefully(), test_multinode_same_host_and_format_parsing(), test_subscription_update_all_coalesces_save(), test_subscription_update_all_emits_updated()

### Community 159 - ".test_port_availability_and_selection"
Cohesion: 0.18
Nodes (4): FreePortTest, pick_free_port(), port_available(), wait_for_port_available()

### Community 211 - "rgb_to_hct"
Cohesion: 0.12
Nodes (18): test_dislike_analyzer(), test_hct_to_rgb_gamut_and_round_trip(), _exit_palette(), _hct(), lerp_color_hex(), lerp_theme_tokens(), _default_viewing_conditions(), _delinearize() (+10 more)

## Knowledge Gaps
- **83 isolated node(s):** `socksicle`, `Material Design Symbols`, `MIT License`, `PySide6 and Qt 6`, `Acceptable use` (+78 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1533 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **88 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tr()` connect `tr` to `Server`, `subscription_fetch.py`, `Connection Manager Settings`, `Sing-box Engine Configuration`, `Animation and Stylesheets`, `set_language`, `GroupHeaderCard`, `Proxy Link Parsing`, `message_box.py`, `Settings and Server Sorting`, `Process Guard Cleanup`, `updater.py`, `MessageBox`, `Routing Rule Editor`, `Main Window Dashboard`, `EditSubscriptionDialog`, `Network Kill Switch`, `Virtual Server Lists`, `test_engines.py`, `test_routing.py`, `startup_utils.py`, `Xray Engine Configuration`, `TUN Connection Handling`, `ScreenAbout`, `screen_about.py`, `Routing Profile Management`, `Proxy Engine Lifecycle`, `test_screen_settings.py`, `Tray and Overlay Widgets`, `Color Picker`, `Sing-box Multihop Chains`, `RoutingExportDialog`, `xray_engine.py`, `Server Row Rendering`, `Header TUN Controls`, `Routing Profile Controls`, `_generate_config`, `Desktop Notifications`, `Floating Taskbar`, `Routing Application Icons`, `Routing Screen Persistence`, `Floating Action Buttons`, `Server Import Dialog`, `ChevronView`, `Animated Radio Buttons`, `Dashboard Traffic and Multihop`, `subscription_store.py`, `HubRow`, `Multihop Selection`, `Routing Import Dialog`, `Traffic Speed Display`, `Profile Name Dialog`, `Subscription Management`, `._on_setting_value_changed`, `TwinSock Profile Tests`, `Telemetry Card`, `Server Filter Tabs`, `Theme Palette Transitions`, `singbox_engine.py`, `Connection Logs`, `test_shadowsocks_parser.py`, `platform_utils.py`, `connection_manager.py`, `Subscription Refresh Tests`, `.import_from_text`, `unittest`, `XrayEngine`, `._build_appearance`, `test_subscription_multinode.py`, `CardActiveServer`?**
  _High betweenness centrality (0.192) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `M3Theme` (e.g. with `_mock_system_tray_and_elevation()` and `ColorPickerDialogTest`) actually correct?**
  _`M3Theme` has 13 INFERRED edges - model-reasoned connections that need verification._
- **What connects `socksicle`, `Material Design Symbols`, `MIT License` to the rest of the system?**
  _83 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Server` be split into smaller, more focused modules?**
  _Cohesion score 0.06666666666666667 - nodes in this community are weakly interconnected._
- **Why does `M3Theme` connect `M3Theme` to `Animation and Stylesheets`, `set_language`, `message_box.py`, `Settings and Server Sorting`, `updater.py`, `MessageBox`, `Routing Rule Editor`, `Main Window Dashboard`, `Virtual Server Lists`, `test_routing.py`, `startup_utils.py`, `Xray Engine Configuration`, `ScreenAbout`, `screen_about.py`, `Routing Profile Management`, `test_screen_settings.py`, `Color Picker`, `Sing-box Multihop Chains`, `THP Subscription Processing`, `RoutingExportDialog`, `Server Row Rendering`, `Header TUN Controls`, `Routing Profile Controls`, `.get_button_style`, `Desktop Notifications`, `Routing Application Icons`, `Routing Screen Persistence`, `Floating Action Buttons`, `Server Import Dialog`, `Experimental Power Button`, `Dashboard Traffic and Multihop`, `Routing List Virtualization`, `Multihop Selection`, `Routing Import Dialog`, `Traffic Speed Display`, `Ping Animation Tests`, `Profile Name Dialog`, `Subscription Management`, `TwinSock Profile Tests`, `Theme Palette Transitions`, `Shared Test Fixtures`, `theme.py`, `app_icon`, `pytest`, `unittest`, `server_model.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `Server` (e.g. with `ResolveEngineRoutingTest` and `TestHysteria2LinkParser`) actually correct?**
  _`Server` has 22 INFERRED edges - model-reasoned connections that need verification._
- **Should `start_linux_death_guard` be split into smaller, more focused modules?**
  _Cohesion score 0.11088709677419355 - nodes in this community are weakly interconnected._