# Graph Report - Socksicle  (2026-12-19)

## Corpus Check
- 198 files · ~193,607 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 2, .graphify-bak 1, .policy 1)

## Summary
- 4403 nodes · 11469 edges · 223 communities (119 shown, 104 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1060 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e405ce98`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Server
- pytest
- test_lan_proxy.py
- Connection Manager Settings
- SingBoxEngine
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
- AddRoutingRuleDialog
- Main Window Dashboard
- EditSubscriptionDialog
- KillSwitchManager
- Virtual Server Lists
- UpdateDialog
- test_routing.py
- startup_utils.py
- server_model.py
- Slot
- ScreenAbout
- screen_about.py
- Routing Profile Management
- Proxy Engine Lifecycle
- .start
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
- theme_transition.py
- Desktop Notifications
- VLESS Links
- Floating Taskbar
- RoutingRuleRow
- Routing Screen Persistence
- Clash Traffic Monitoring
- Floating Action Buttons
- Server Import Dialog
- SlideContainer
- Experimental Power Button
- get_portal_accent_color
- Native Startup Events
- Animated Radio Buttons
- Dashboard Traffic and Multihop
- TaskbarView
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
- test_theme.py
- test_twinsock.py
- Telemetry Card
- Material Scroll Area
- Settings Option Cards
- Server Filter Tabs
- Theme Palette Transitions
- Shared Test Fixtures
- test_singbox_version.py
- .apply_theme
- Connection Logs
- Desktop Features and Security
- WavyLinearProgressBar
- test_shadowsocks_parser.py
- test_multihop.py
- M3Theme
- Tray Menu Tests
- Circular Avatar Cache
- SlideDeck
- server_list_panel.py
- platform_utils.py
- pytest
- test_killswitch_async_race_conditions
- SegmentedPillBar
- Animated Avatar
- Settings Combo Box
- theme.py
- _AsyncProbeJob
- Settings Persistence
- Scrollbar Overlay
- Linux Clash Control
- Third-party Licensing
- Connection Thread Dispatch
- Ping Reorder Motion
- .auto_import_from_clipboard
- start_linux_death_guard
- Desktop Engineering Guidelines
- Dashboard Screenshot
- test_killswitch.py
- Server Group Reveal
- .clean_stale_rules
- RoutingRule
- _Socks5RateLimitedServer
- ._build_appearance
- .apply_theme
- grant_tun_capabilities
- Privacy and Subscriptions
- Windows OTA Updates
- test_platform_admin_utils.py
- _conflict_manager
- Hardware ID Field
- About Screen Preview
- Settings Screen Preview
- server_model.py
- show_lan_qr_dialog
- get_single_instance_name
- geo_utils.py
- SingBoxDaemon
- set_autostart
- Traffic Direction Arrows
- multihop_colors.py
- Wintun Permissions
- Server Dialog Tests
- build_config
- Connection Toggle Shortcut
- test_subscription_multinode.py
- _FakeProc
- detect_flag
- LinuxTunError
- Settings Card Spacing
- CardActiveServer
- test_subscription_ui_and_management_flow
- _reset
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
- validate_github_url
- prepare_file_dialog_theme
- _QuicPingProtocol
- hct.py
- BottomFadeOverlay
- humanize_error
- .__init__
- TestControlAPI
- build_pre_match_rules
- _lerp_color
- _SmoothTile
- export_payload
- ProxyEngineBaseTest
- .is_expired
- test_about_update_check.py

## God Nodes (most connected - your core abstractions)
1. `tr()` - 288 edges
2. `M3Theme` - 160 edges
3. `Server` - 141 edges
4. `RoundedWindow` - 119 edges
5. `ProxyProtocol` - 102 edges
6. `SettingsScreen` - 100 edges
7. `ConnectionManager` - 89 edges
8. `MessageBox` - 88 edges
9. `SingBoxEngine` - 68 edges
10. `ServerListPanel` - 66 edges

## Surprising Connections (you probably didn't know these)
- `main_win()` --uses--> `ProxyProtocol`  [INFERRED]
  tests/conftest.py → utils/server_model.py
- `test_xray_custom_dns()` --uses--> `ProxyProtocol`  [INFERRED]
  tests/test_custom_dns.py → utils/server_model.py
- `test_xray_rejects_dot_dns()` --uses--> `ProxyProtocol`  [INFERRED]
  tests/test_custom_dns.py → utils/server_model.py
- `ResolveEngineRoutingTest` --uses--> `ProxyProtocol`  [INFERRED]
  tests/test_engine_manager.py → utils/server_model.py
- `TestSingBoxHysteria2Config` --uses--> `ProxyProtocol`  [INFERRED]
  tests/test_hysteria2.py → utils/server_model.py

## Import Cycles
- 2-file cycle: `utils/routing_profiles.py -> utils/routing_rules.py -> utils/routing_profiles.py`

## Communities (223 total, 104 thin omitted)

### Community 0 - "Server"
Cohesion: 0.06
Nodes (35): test_singbox_tun_custom_dns(), TestHysteria2LinkParser, TestServerModelRoundTrip, test_singbox_config_includes_routing_rules(), _flat_names(), test_expired_selection_keeps_connected_server(), test_hotswap_xhttp_shows_info_dialog(), test_selection_subscription_update_and_fallback() (+27 more)

### Community 1 - "pytest"
Cohesion: 0.05
Nodes (22): _magic_for_this_platform(), _make_file(), _qapp_available(), _qapp_available(), _qapp_available(), test_base_test_exit_status_and_no_real_startup(), test_windows_transaction_keeps_or_restores_correct_files(), wait_for() (+14 more)

### Community 2 - "test_lan_proxy.py"
Cohesion: 0.12
Nodes (14): _sample_server(), test_build_socks5_uri_and_password_generation(), test_lan_ip_discovery_filters_loopback_linklocal_and_tun(), test_lan_ip_discovery_prefers_default_route_ip(), test_singbox_and_xray_reject_invalid_lan_config(), test_singbox_lan_inbound_disabled_noauth_and_auth(), test_xray_lan_inbound_noauth_and_auth(), _resolve_ips() (+6 more)

### Community 3 - "Connection Manager Settings"
Cohesion: 0.06
Nodes (18): test_connect_disconnect_updates_the_ui(), ConnectionManagerApplySettingsTest, ConnectionManagerDisconnectTest, ConnectionManagerInitTest, ConnectionManagerPingTest, ConnectionManagerProbeTest, ConnectionManagerSwitchEngineTest, ConnectionManagerToggleSerializationTest (+10 more)

### Community 4 - "SingBoxEngine"
Cohesion: 0.13
Nodes (6): test_singbox_engine_get_clash_api_info(), SecureConfigFileTest, _completed(), test_tun_conflict_hint_and_parsing(), SingBoxEngineBridgeLifecycleTest, SingBoxEngine

### Community 5 - "ping.py"
Cohesion: 0.04
Nodes (50): _qapp_available(), test_disconnect_cancels_inflight_geo_and_ping_token(), _auto_cleanup_ping_servers(), _RawListener, _Socks5TestServer, test_async_batch_ping_job_execution_and_options(), test_async_direct_http_ping_headers_and_failure(), _run() (+42 more)

### Community 6 - "Animation and Stylesheets"
Cohesion: 0.05
Nodes (13): motion_on(), test_real_classic_page_and_group_transitions(), test_shortcuts_registered_on_main_window(), fluid_easing(), motion_enabled(), spatial_easing(), build_app_stylesheet(), set_role() (+5 more)

### Community 7 - "set_language"
Cohesion: 0.05
Nodes (29): _format_signature(), _restore_language(), test_i18n_catalogs_integrity(), test_live_language_switch_retranslates_open_settings_and_navigation(), test_lookup_fallbacks_and_plural_rules(), _used_tr_keys(), test_expiry_display_distinguishes_unlimited_expired_and_partial_days(), test_platform_elevation_and_killswitch_rules() (+21 more)

### Community 8 - "GroupHeaderCard"
Cohesion: 0.06
Nodes (5): ChevronView, ElidedLabel, GroupHeaderCard, _solid_icon(), RoutingSectionHeader

### Community 9 - "Proxy Link Parsing"
Cohesion: 0.07
Nodes (27): _b64_encode(), _b64_encode_json(), TestFromLinkBackwardCompat, TestOptimizations, TestParseHysteria2Link, TestParseTrojanLink, TestParseTuicLink, TestParseVlessLink (+19 more)

### Community 10 - "message_box.py"
Cohesion: 0.08
Nodes (26): test_apply_hyprland_window_rules(), test_configure_main_window_floating(), test_configure_main_window_tiling(), test_default_window_size_scales_for_desktop_and_compact(), test_floating_desktops(), test_get_resize_edge(), test_hyprland_reload_restores_main_window_float(), test_override_env() (+18 more)

### Community 11 - "geo_utils.py"
Cohesion: 0.29
Nodes (7): FakeSocket, _response(), test_parser_reads_valid_responses(), test_parser_rejects_errors_and_malformed_input(), test_parser_sets_socket_timeout(), test_parser_trims_body_to_content_length(), _read_http_response()

### Community 13 - "Process Guard Cleanup"
Cohesion: 0.07
Nodes (26): CleanupTest, importlib_rmtree(), MarkerTest, ProcessLivenessPlatformTest, test_wait_for_tun_adapter_gone_scenarios(), cleanup_stale_engines(), _is_zombie(), _kernel32() (+18 more)

### Community 14 - "updater.py"
Cohesion: 0.10
Nodes (25): build_bundle(), main(), exact_version(), module_files(), parse_manifest(), runtime_id(), safe_child(), sha256_file() (+17 more)

### Community 15 - "MessageBox"
Cohesion: 0.05
Nodes (10): MessageBox, apply_button_style(), BadgeWidget, ButtonRole, get_card_stylesheet(), get_icon_style(), Icon, _parse_badge_color() (+2 more)

### Community 16 - "AddRoutingRuleDialog"
Cohesion: 0.13
Nodes (3): test_add_routing_rule_dialog(), AddRoutingRuleDialog, _create_input()

### Community 17 - "Main Window Dashboard"
Cohesion: 0.06
Nodes (11): test_experiment_gate_does_not_replace_saved_window_geometry(), test_tun_linux_grant_capabilities_success_and_failure(), test_sub_update_failed_modal_suppression(), test_ctrl_r_refreshes_selected_subscription(), test_ctrl_r_suppressed_when_focus_in_line_edit(), test_main_window_server_sort_and_ping_finished(), test_window_show_and_activate(), main_win() (+3 more)

### Community 19 - "KillSwitchManager"
Cohesion: 0.17
Nodes (3): test_killswitch_cleanup_and_encoding_safety(), test_read_windows_policy(), KillSwitchManager

### Community 20 - "Virtual Server Lists"
Cohesion: 0.08
Nodes (11): _qapp_available(), test_grouped_search_filters_each_group_once(), test_server_row_reuses_text_without_country_tiles(), test_shared_fonts_across_animated_radio_buttons(), test_virtualization_ping_result_updates_when_scrolled_into_view(), test_virtualization_rebinds_only_rows_entering_the_window(), track(), test_virtualization_scrolling_updates_visible_window() (+3 more)

### Community 21 - "UpdateDialog"
Cohesion: 0.09
Nodes (7): test_update_dialog_falls_back_to_official_installer_on_verification_error(), test_update_dialog_prepares_helper_then_uses_normal_shutdown(), _LegalTextEdit, _DeltaDownloadJob, _DeltaDownloadWorker, _GitUpdateJob, UpdateDialog

### Community 22 - "test_routing.py"
Cohesion: 0.06
Nodes (25): _qapp_available(), test_add_routing_rule_dialog_action_bar(), test_build_singbox_rules(), test_build_xray_rules(), test_clean_rule_value(), test_clean_rule_value_query_and_fragment(), test_favicon_cache_dir_isolation_and_getattr(), test_favicon_resolver_offline() (+17 more)

### Community 23 - "startup_utils.py"
Cohesion: 0.03
Nodes (34): _apply_platform_style(), main(), parse_args(), _show_update_result(), CLIMinimizedTest, ExitCodeTest, LinuxPathTest, NoConsoleStreamTest (+26 more)

### Community 24 - "server_model.py"
Cohesion: 0.05
Nodes (29): test_xray_custom_dns(), test_xray_rejects_dot_dns(), CheckLocalPortTest, EngineBinaryDiscoveryAndUsabilityTest, EngineMetadataAndTargetTest, EngineIntegrationTest, _free_port(), _FakeServer (+21 more)

### Community 26 - "ScreenAbout"
Cohesion: 0.08
Nodes (15): run_base_test(), test_app_version_does_not_probe_cwd(), test_screen_about_full_flow(), test_system_info_and_device_name_retrieval(), test_update_dialog_renders_markdown_and_screen_about_integration(), get_real_core_engine(), get_real_hwid(), get_real_os_version() (+7 more)

### Community 27 - "screen_about.py"
Cohesion: 0.08
Nodes (7): is_multihop_gesture(), format_legal_html(), LegalDialog, apply_m3_scrollbar(), get_m3_scrollbar_stylesheet(), Contributor, ui_font()

### Community 28 - "Routing Profile Management"
Cohesion: 0.08
Nodes (30): test_delete_routing_profile(), test_export_and_import_all_profiles_bundle(), test_export_and_import_single_profile(), test_list_and_get_active_profiles(), test_rename_routing_profile(), test_switch_routing_profile(), test_export_routing_payload(), test_import_routing_corrupt_json() (+22 more)

### Community 30 - ".start"
Cohesion: 0.11
Nodes (6): PdeathsigAndProcessLifecycleTest, SingBoxEngineTunCapabilitiesTest, test_linux_engine_starts_chain_with_both_nodes(), test_is_singbox_version_supported(), is_singbox_version_supported(), _tun_device_check()

### Community 32 - "Color Picker"
Cohesion: 0.07
Nodes (4): ColorPickerDialogTest, ColorPickerDialog, _HueBar, _SVPlane

### Community 33 - "Sing-box Multihop Chains"
Cohesion: 0.07
Nodes (19): TestWriteConfig, SingBoxDnsServerTest, _apply_tunnel_options(), _build_dns_servers(), _build_mux_block(), _build_node_outbound(), _build_singbox_dns_server(), _checked_dns_port() (+11 more)

### Community 34 - "THP Subscription Processing"
Cohesion: 0.08
Nodes (11): test_thp_async_probe_and_queue(), test_thp_dns_cache_and_single_flight(), test_thp_dns_timeout_does_not_poison_cache(), test_thp_probe_sync_scenarios(), test_thp_sort_key_order(), fake_probe(), parse_target_endpoint(), Thp (+3 more)

### Community 35 - "test_smart_search.py"
Cohesion: 0.15
Nodes (13): test_combined_filters(), test_filter_by_country(), test_filter_by_ping(), test_filter_by_protocol(), test_filter_offline(), test_free_text_search_remains_functional(), test_parse_search_query_empty(), test_parse_smart_filters() (+5 more)

### Community 37 - "xray_engine.py"
Cohesion: 0.06
Nodes (23): EngineRegistryAndLookupTest, _qapp_available(), ResolveEngineRoutingTest, fake_check(), EngineTypeTest, _click_event(), test_connecting_animation_and_status(), test_engine_setting_selection_and_transitions() (+15 more)

### Community 38 - "Test Workflow"
Cohesion: 0.06
Nodes (37): concurrency, cancel-in-progress, group, QT_QPA_PLATFORM, jobs, lint, test, permissions (+29 more)

### Community 39 - "Server Row Rendering"
Cohesion: 0.14
Nodes (3): test_lazy_timer_and_animation_allocation(), ServerItem, WidgetPool

### Community 40 - "Header TUN Controls"
Cohesion: 0.06
Nodes (7): main_win(), _qapp_available(), test_header_buttons_emit(), ExpressiveStack, _OutgoingPage, HeaderBar, TunToggleBar

### Community 41 - "test_single_instance.py"
Cohesion: 0.14
Nodes (7): test_notify_nonexistent_server_fails_cleanly(), test_server_and_client_notification(), test_setup_single_instance_server_registers_about_to_quit(), test_setup_single_instance_server_without_qapp(), notify_running_instance(), setup_single_instance_server(), SingleInstanceServer

### Community 42 - "Sing-box Outbound Transports"
Cohesion: 0.09
Nodes (21): TestSingBoxHysteria2Config, SingBoxTuicConfigTest, _build_singbox_anytls_outbound(), _build_singbox_http_outbound(), _build_singbox_hysteria2_outbound(), _build_singbox_ss_outbound(), _build_singbox_transport(), _build_singbox_trojan_outbound() (+13 more)

### Community 43 - "Release Workflow"
Cohesion: 0.07
Nodes (31): name, runs-on, steps, name, runs-on, steps, jobs, build-linux (+23 more)

### Community 44 - "Routing Profile Controls"
Cohesion: 0.11
Nodes (10): _qapp_available(), test_routing_profile_bar_import_action_invalid_json(), test_routing_profile_bar_import_action_success(), test_routing_profile_bar_initialization(), test_routing_profile_bar_new_profile_action(), test_format_routing_error(), RoutingProfileBar, clone_routing_profile() (+2 more)

### Community 45 - "_generate_config"
Cohesion: 0.08
Nodes (12): _FakeServer, _qapp_available(), SingBoxPortsConfigTest, SingBoxSelectorActiveServerTest, SingBoxSSConfigTest, SingBoxTransportTest, SingBoxTrojanConfigTest, SingBoxTunConfigTest (+4 more)

### Community 46 - "TwinSock Cryptography"
Cohesion: 0.12
Nodes (19): test_vault_sealing_properties(), test_vault_tamper_and_legacy_handling(), _seal_subscription(), _b64url(), _b64url_decode(), decrypt_field(), _derive_key_v3(), detokenize() (+11 more)

### Community 47 - "theme_transition.py"
Cohesion: 0.25
Nodes (6): lerp_color_hex(), lerp_theme_tokens(), _delinearize(), _linearize(), _blend_hex(), _hex_to_rgba()

### Community 48 - "Desktop Notifications"
Cohesion: 0.30
Nodes (4): test_notification_manager_all_types_enabled(), test_notification_manager_individual_toggles(), test_notification_manager_master_disabled(), NotificationManager

### Community 49 - "VLESS Links"
Cohesion: 0.14
Nodes (15): test_generate_singbox_vless_outbounds(), test_generate_xray_vless_outbounds(), test_parse_vless_variants_and_invalid_inputs(), test_round_trip_export_and_parse(), test_to_server_and_from_server_bridge(), _default_alpn(), effective_sni(), export_vless_url() (+7 more)

### Community 51 - "RoutingRuleRow"
Cohesion: 0.16
Nodes (5): test_routing_rule_row_app_subtitle(), test_squircle_icon_widget(), _color_alpha(), RoutingRuleRow, SquircleIconWidget

### Community 52 - "Routing Screen Persistence"
Cohesion: 0.14
Nodes (10): test_routing_screen_view_with_profile_bar_integration(), test_migration_empty_settings(), test_migration_legacy_flat_config_to_default_profile(), test_routing_screen_empty_state_and_theme(), test_routing_screen_rule_deletion_isolated(), RoutingScreenView, ensure_routing_profiles(), get_profile_rules() (+2 more)

### Community 53 - "Clash Traffic Monitoring"
Cohesion: 0.08
Nodes (5): test_clash_traffic_monitor_handles_closed_fp_attribute_error(), test_clash_traffic_monitor_handles_timeout_then_data(), test_clash_traffic_monitor_streams_and_stops(), on_traffic(), ClashTrafficMonitor

### Community 54 - "Floating Action Buttons"
Cohesion: 0.09
Nodes (4): FloatingAddButton, FloatingButton, FloatingSearchButton, _mix()

### Community 56 - "SlideContainer"
Cohesion: 0.17
Nodes (3): test_slide_container_sizing_and_transitions(), SlideContainer, _on_done()

### Community 58 - "get_portal_accent_color"
Cohesion: 0.11
Nodes (7): M3ThemeTest, XDGPortalThemeTest, get_portal_accent_color(), get_portal_color_scheme(), _parse_portal_accent_color(), read_portal_setting(), _unwrap_dbus_variant()

### Community 59 - "Native Startup Events"
Cohesion: 0.14
Nodes (5): _make_msg(), __new__(), test_tray_and_power_native_filters(), LinuxDBusPowerNetworkFilter, _subscribe_dbus_signal()

### Community 60 - "Animated Radio Buttons"
Cohesion: 0.11
Nodes (3): AnimatedRadioButton, _get_shared_fonts(), role_colors()

### Community 61 - "Dashboard Traffic and Multihop"
Cohesion: 0.19
Nodes (3): test_screen_main_traffic_widget_setting_toggle(), test_conditional_badge_tracks_status_without_empty_space(), ScreenMain

### Community 62 - "TaskbarView"
Cohesion: 0.15
Nodes (3): test_keyboard_nav_and_search_respect_reduced_motion(), test_ctrl_f_search_toggle_and_focus(), TaskbarView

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
Cohesion: 0.18
Nodes (4): test_power_click_cancel_and_hide(), test_reduced_motion_classic_controls(), test_experiment_hidden_at_start_even_if_saved(), HeroPowerButton

### Community 68 - "Ping List Reordering"
Cohesion: 0.15
Nodes (4): test_alt_on_ping_animation_surface_does_not_dispatch_ordinary_click(), PingReorder, _Row, row_identity()

### Community 69 - "Animated Copy Button"
Cohesion: 0.07
Nodes (3): _AccentCard, _lerp_color(), _MorphCopyButton

### Community 70 - "subscription_store.py"
Cohesion: 0.04
Nodes (44): test_subscription_metadata_and_description(), _mock_resp(), _sized_resp(), test_is_cross_origin(), test_pinned_connection_tcp_to_ip_tls_to_hostname(), test_read_limited_body_chunked(), test_read_limited_body_slowloris_timeout(), test_redirect_cross_origin_strips_xhwid() (+36 more)

### Community 72 - "Multihop Selection"
Cohesion: 0.19
Nodes (16): item_by_key(), node(), test_alt_click_selects_and_clears_without_touching_live_connection(), test_alt_x_clears_prepared_pair(), test_configure_shortcut_is_gone_and_status_badge_is_not_an_action(), test_connect_rechecks_both_hops_for_xray_bridge(), test_draft_dialog_does_not_offer_live_connection_swap(), test_experiments_controls_multihop() (+8 more)

### Community 74 - "Traffic Speed Display"
Cohesion: 0.21
Nodes (6): _app(), test_format_speed_units(), test_screen_main_traffic_widget_visibility_and_position(), test_traffic_speed_widget_updates_and_resets(), TrafficSpeedWidget, format_speed()

### Community 76 - "Tray Pause Tests"
Cohesion: 0.11
Nodes (4): pause_context(), test_kill_switch_blocks_pause_and_never_touches_rules(), test_tray_pause_uses_exact_active_server_even_if_other_row_selected(), test_unavailable_target_cancels_pause_without_changing_servers()

### Community 78 - "common.py"
Cohesion: 0.20
Nodes (7): test_files_match(), _binary_name(), _find_binary(), _local_bin_subdir(), _binary_name(), _binary_name(), _files_match()

### Community 79 - "Ping Animation Tests"
Cohesion: 0.15
Nodes (8): _FakeBatchJob, _make_window(), _qapp_available(), _srv(), test_main_window_reentry_guards(), test_panel_ping_all_flow_and_hidden_row(), __init__(), test_ping_result_matches_by_identity_across_rebind()

### Community 81 - "Windows Job Objects"
Cohesion: 0.18
Nodes (7): WinJobTest, assign_process_to_job(), get_engine_job_object(), _get_kernel32(), _IO_COUNTERS, _JOBOBJECT_BASIC_LIMIT_INFORMATION, _JOBOBJECT_EXTENDED_LIMIT_INFORMATION

### Community 82 - "Subscription Management"
Cohesion: 0.10
Nodes (10): _link(), test_subscription_add_remote_title_and_deduplication(), test_subscription_update_remote_title_and_custom_overrides(), test_subscription_import_drops_insecure_flag(), test_subscription_pinned_cert_does_not_disable_singbox_tls(), test_multinode_same_host_and_format_parsing(), _drop_untrusted_insecure(), SubscriptionManager (+2 more)

### Community 83 - "test_theme.py"
Cohesion: 0.16
Nodes (12): test_amoled_palette_is_pure_monochrome(), test_custom_seed_resolution(), test_dislike_analyzer(), test_dominant_color_extraction(), test_hct_blue_seed_keeps_its_hue_in_palette(), test_hct_matches_material_reference(), test_hct_to_rgb_gamut_and_round_trip(), test_matugen_import_harmonization_and_status_tokens() (+4 more)

### Community 84 - "test_twinsock.py"
Cohesion: 0.24
Nodes (7): _ss_link(), test_export_import_and_file_safety(), test_share_token_edge_cases_and_tampering(), test_share_token_roundtrips_and_bundles(), test_subscription_and_secret_fields_sealing(), decrypt_share(), decrypt_share_payload()

### Community 89 - "Theme Palette Transitions"
Cohesion: 0.14
Nodes (4): apply_theme_tokens(), theme_tokens(), ThemeSnapshotFade, clear_cache()

### Community 90 - "Shared Test Fixtures"
Cohesion: 0.14
Nodes (8): _disable_sub_auto_update(), _drain_qt_threadpool(), _forbid_privileged_commands(), guarded(), _isolate_app_config_dir(), main_win(), _mock_system_tray_and_elevation(), qapp()

### Community 91 - "test_singbox_version.py"
Cohesion: 0.19
Nodes (8): test_get_singbox_version_no_binary(), test_get_singbox_version_parses_stdout(), test_get_singbox_version_unknown_on_failure(), test_parse_singbox_version_invalid(), test_parse_singbox_version_supported_formats(), _find_binary(), get_singbox_version(), parse_singbox_version()

### Community 92 - ".apply_theme"
Cohesion: 0.13
Nodes (5): _coerce_seed(), _detect_linux_wallpaper_path(), get_linux_wallpaper_accent_color(), _get_preferred_scheme_type(), _normalize_matugen_scheme_type()

### Community 94 - "Desktop Features and Security"
Cohesion: 0.19
Nodes (13): MPL-2.0, Local profile data, LAN Proxy Gateway, Local SOCKS5 and HTTP proxy, Material 3, Routing profiles, Socksicle на русском, Socksicle Desktop (+5 more)

### Community 96 - "test_shadowsocks_parser.py"
Cohesion: 0.21
Nodes (11): _b64_encode(), _make_aead2022_link(), _make_legacy_link(), _make_sip002_link(), test_server_model_formats_and_serialization(), test_sip008_json_parsing_and_security(), test_ss_parser_plugins_and_decoding(), decode_ss_link() (+3 more)

### Community 97 - "test_multihop.py"
Cohesion: 0.13
Nodes (11): test_async_probe_job_delivers_result_via_signal(), _chain_config(), pair(), test_chain_readiness_checks_end_to_end(), test_config_has_no_direct_or_single_hop_route(), test_ip_entry_needs_no_direct_dns(), test_linux_tun_chain_uses_native_redirect_without_bypass(), test_unsupported_expired_or_same_endpoint_fails_before_build() (+3 more)

### Community 98 - "M3Theme"
Cohesion: 0.08
Nodes (18): test_settings_screen_lan_section_and_qr_dialog(), _qapp_available(), test_settings_screen_notifications_hub_and_navigation(), test_settings_screen_notifications_toggles_and_live_values(), test_routing_screen_dynamic_live_height_updates(), _qapp_available(), test_appearance_scale_control_persists_value(), test_appearance_section_theme_spec_and_swatches() (+10 more)

### Community 99 - "Tray Menu Tests"
Cohesion: 0.15
Nodes (6): _menu_texts(), _walk(), _qapp_available(), test_collapse_toggle_does_not_rebuild_tray_menu(), test_subscription_update_rebuilds_tray_menu(), test_tray_disconnect_action_requests_disconnect()

### Community 100 - "Circular Avatar Cache"
Cohesion: 0.10
Nodes (4): _AvatarFetchJob, CircularAvatarView, _UpdateCheckJob, get_socksicle_user_agent()

### Community 102 - "server_list_panel.py"
Cohesion: 0.08
Nodes (11): create_or_update_group_card(), app_icon(), icon(), pixmap(), resolve_group_icon(), set_button_icon(), set_label_icon(), svg_file() (+3 more)

### Community 103 - "platform_utils.py"
Cohesion: 0.10
Nodes (19): test_check_tun_capabilities(), test_get_log_dir_is_inside_config_dir_on_linux(), test_platform_admin_and_elevation(), test_systemd_resolved_and_rule_sync_marker(), check_tun_capabilities(), _cleanup_for_restart(), elevate_restart(), _find_getcap() (+11 more)

### Community 104 - "pytest"
Cohesion: 0.12
Nodes (25): _fake_runtime(), _make_fake_resp(), _synthetic_release(), test_bad_manifest_or_file_does_not_leave_staging(), test_confirmed_byte_ranges_are_bounded_and_reassembled(), opened(), test_download_and_stage_delta_rejects_bad_archive_sha256(), test_download_and_stage_delta_stages_verified_files_without_installing() (+17 more)

### Community 106 - "SegmentedPillBar"
Cohesion: 0.23
Nodes (3): test_segmented_pill_bar(), test_segmented_pill_bar_rapid_clicks(), SegmentedPillBar

### Community 109 - "theme.py"
Cohesion: 0.16
Nodes (7): _calculate_image_colorfulness(), _harmonize_hue(), _piecewise_value(), _rgb_to_lch(), _rotated_hue(), _sanitize_degrees(), _srgb_to_linear()

### Community 110 - "_AsyncProbeJob"
Cohesion: 0.12
Nodes (3): _StartOkEngine, test_killswitch_async_execution_and_reporting(), _WorkerJob

### Community 111 - "Settings Persistence"
Cohesion: 0.21
Nodes (5): test_save_manual_servers_atomic(), test_save_manual_servers_failure_preserves_original(), test_save_settings_is_atomic_and_handles_oserror(), test_share_key_generation_and_persistence(), ServerManager

### Community 114 - "Third-party Licensing"
Cohesion: 0.22
Nodes (10): GPL-3.0, Material Design Symbols, MIT License, PySide6 and Qt 6, Third-party licenses, Лицензии стороннего ПО, Acceptable use, Terms of service (+2 more)

### Community 116 - "Connection Thread Dispatch"
Cohesion: 0.10
Nodes (4): test_connection_dispatch_and_threading_contract(), _PauseJob, _ShutdownJob, _ToggleJob

### Community 117 - "Ping Reorder Motion"
Cohesion: 0.40
Nodes (7): prepare(), respond(), test_actually_reorders_and_click_tracks_painted_row(), test_keyboard_and_results_pending_choose_current_row(), test_offscreen_reorder_keeps_active_widgets(), test_reduced_motion_and_non_ping_sort(), test_virtualized_scroll_and_filter_interrupt()

### Community 118 - ".auto_import_from_clipboard"
Cohesion: 0.20
Nodes (4): test_ctrl_v_auto_import_empty_clipboard(), test_ctrl_v_auto_import_valid_server(), test_ctrl_v_inside_line_edit_performs_paste_without_import(), test_ctrl_v_switches_to_main_tab_when_on_settings()

### Community 119 - "start_linux_death_guard"
Cohesion: 0.21
Nodes (4): LinuxDeathGuardTest, launcher(), _resolve_guard_cmd(), start_linux_death_guard()

### Community 120 - "Desktop Engineering Guidelines"
Cohesion: 0.25
Nodes (6): Desktop engineering rules, Graphify code navigation, Proxy DNS routing, Contributing, Offscreen Qt tests, HTTPS subscriptions

### Community 121 - "Dashboard Screenshot"
Cohesion: 0.22
Nodes (9): Search magnifier, Speedometer dial, World map globe, Speed gauge, Home tab, Disconnected proxy and TUN switch, Server protocol and latency, Socksicle server list (+1 more)

### Community 122 - "test_killswitch.py"
Cohesion: 0.17
Nodes (10): _NetshResult, test_clean_stale_linux_without_root_warns(), test_clean_stale_windows_without_admin(), test_killswitch_basics_and_admin_check(), test_killswitch_linux_nftables_lifecycle_and_rollback(), test_killswitch_windows_failure_safeties(), test_killswitch_windows_lifecycle_and_multinode(), _windows_killswitch() (+2 more)

### Community 125 - "RoutingRule"
Cohesion: 0.21
Nodes (10): test_routing_profile_bar_export_actions(), test_create_and_clone_routing_profile(), test_get_profile_rules(), test_save_and_load_routing_rules_active_profile_sync(), test_export_routing_rules_file(), test_import_routing_rules_roundtrip(), test_routing_rule_auto_id_and_load_dedup(), test_routing_rule_model() (+2 more)

### Community 130 - ".apply_theme"
Cohesion: 0.21
Nodes (3): test_settings_screen_card_routing_theme(), test_settings_screen_routing_section(), test_settings_screen_sort_combo()

### Community 131 - "grant_tun_capabilities"
Cohesion: 0.18
Nodes (6): _make_getcap_output(), fake_run(), TestCapabilities, grant_tun_capabilities(), has_tun_capabilities(), _which()

### Community 132 - "Privacy and Subscriptions"
Cohesion: 0.29
Nodes (7): External subscription updates, Local installation ID, Network traffic no-logs policy, Privacy policy, Voluntary diagnostic sharing, Политика конфиденциальности, Independent subscription providers

### Community 133 - "Windows OTA Updates"
Cohesion: 0.29
Nodes (4): Update rollback, utils.ota_bundle, Windows modular OTA, GitHub Releases

### Community 134 - "test_platform_admin_utils.py"
Cohesion: 0.15
Nodes (6): test_grant_tun_capabilities_and_polkit(), test_grant_tun_capabilities_copies_from_read_only_appimage(), test_grant_tun_capabilities_syncs_from_appdir_when_passed_config_path(), test_grant_tun_capabilities_updates_when_sha256_differs_same_size(), test_grant_tun_capabilities_windows_missing_statvfs(), test_tun_polkit_rule_guards_ppid()

### Community 135 - "_conflict_manager"
Cohesion: 0.29
Nodes (3): _conflict_manager(), _StubEngine, test_tun_conflict_retry_lifecycle()

### Community 137 - "About Screen Preview"
Cohesion: 0.33
Nodes (6): About information tab, Device and core versions, Socksicle About screen, Support logs, TwinSock key for tws3 links, Purple Socksicle emblem

### Community 138 - "Settings Screen Preview"
Cohesion: 0.33
Nodes (6): Settings gear tab, Appearance and notifications, Connection and routing, Ping and subscription settings, Socksicle settings screen, Tunnel and LAN proxy

### Community 139 - "server_model.py"
Cohesion: 0.24
Nodes (10): _make_server(), test_sort_servers_by_alphabet(), test_sort_servers_by_country(), test_sort_servers_by_ping(), test_sort_servers_by_ping_tie_breaker(), test_sort_servers_by_protocol(), test_sort_servers_default(), test_subscription_groups_not_mixed() (+2 more)

### Community 140 - "show_lan_qr_dialog"
Cohesion: 0.17
Nodes (7): _build_qr_overlay_dialog(), mousePressEvent(), paintEvent(), _qr_image(), show_lan_qr_dialog(), _copy_uri(), show_server_qr_dialog()

### Community 141 - "get_single_instance_name"
Cohesion: 0.22
Nodes (3): SingleInstanceLockTest, acquire_single_instance_lock(), get_single_instance_name()

### Community 142 - "geo_utils.py"
Cohesion: 0.27
Nodes (7): _drain_trailers(), fetch_ip_info_via_proxy(), get_flag_emoji(), _read_chunked_body(), _recv_exact(), _recv_line(), _recv_until()

### Community 144 - "set_autostart"
Cohesion: 0.28
Nodes (4): test_autostart_lifecycle_cross_platform(), get_autostart_desktop_path(), is_autostart_enabled(), set_autostart()

### Community 146 - "multihop_colors.py"
Cohesion: 0.32
Nodes (4): _exit_palette(), _hct(), tone(), _palette_tone()

### Community 147 - "Wintun Permissions"
Cohesion: 0.40
Nodes (5): Wintun License, TUN permissions, Linux Polkit authorization, System-wide TUN, Wintun

### Community 149 - "build_config"
Cohesion: 0.36
Nodes (3): TestBuildConfig, build_config(), local_rule_sets()

### Community 151 - "test_subscription_multinode.py"
Cohesion: 0.06
Nodes (12): _capture_req_urlopen(), _finish_subscription_batch(), _header(), _refusing_open(), mock_open(), _stub_public_dns(), test_http_client_exceptions_handled_gracefully(), test_subscription_manager_sends_stable_installation_hwid() (+4 more)

### Community 153 - "detect_flag"
Cohesion: 0.25
Nodes (4): clean_server_name_and_emoji(), detect_flag(), extract_name_and_emoji(), country_key()

### Community 158 - "_reset"
Cohesion: 0.33
Nodes (4): main_win(), _qapp_available(), vault_env(), _reset()

### Community 159 - ".test_port_availability_and_selection"
Cohesion: 0.18
Nodes (4): FreePortTest, pick_free_port(), port_available(), wait_for_port_available()

### Community 208 - "validate_github_url"
Cohesion: 0.33
Nodes (3): test_validate_github_url_allowlist(), _SafeRedirectHandler, validate_github_url()

### Community 211 - "hct.py"
Cohesion: 0.36
Nodes (7): _default_viewing_conditions(), hct_to_rgb(), _lstar_from_y(), _matmul(), _ViewingConditions, _xyz_from_jch(), _y_from_lstar()

### Community 223 - "test_about_update_check.py"
Cohesion: 0.16
Nodes (9): _release_response(), test_about_button_checks_selected_channel(), _copy_body(), download_archive(), advance(), content_length(), fetch(), opened() (+1 more)

## Knowledge Gaps
- **83 isolated node(s):** `socksicle`, `Material Design Symbols`, `MIT License`, `PySide6 and Qt 6`, `Acceptable use` (+78 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1533 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **104 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tr()` connect `set_language` to `Server`, `pytest`, `test_lan_proxy.py`, `Connection Manager Settings`, `SingBoxEngine`, `ping.py`, `Animation and Stylesheets`, `GroupHeaderCard`, `Proxy Link Parsing`, `message_box.py`, `Settings and Server Sorting`, `updater.py`, `MessageBox`, `AddRoutingRuleDialog`, `Main Window Dashboard`, `EditSubscriptionDialog`, `KillSwitchManager`, `Virtual Server Lists`, `UpdateDialog`, `test_routing.py`, `startup_utils.py`, `server_model.py`, `Slot`, `ScreenAbout`, `screen_about.py`, `Routing Profile Management`, `Proxy Engine Lifecycle`, `.start`, `Tray and Overlay Widgets`, `Color Picker`, `Sing-box Multihop Chains`, `RoutingExportDialog`, `xray_engine.py`, `Server Row Rendering`, `Header TUN Controls`, `Routing Profile Controls`, `_generate_config`, `Desktop Notifications`, `Floating Taskbar`, `RoutingRuleRow`, `Routing Screen Persistence`, `Floating Action Buttons`, `Server Import Dialog`, `Animated Radio Buttons`, `Dashboard Traffic and Multihop`, `subscription_store.py`, `HubRow`, `Multihop Selection`, `Routing Import Dialog`, `Profile Name Dialog`, `Subscription Management`, `test_twinsock.py`, `Telemetry Card`, `Server Filter Tabs`, `Connection Logs`, `M3Theme`, `server_list_panel.py`, `platform_utils.py`, `Connection Thread Dispatch`, `test_killswitch.py`, `.clean_stale_rules`, `._build_appearance`, `.apply_theme`, `show_lan_qr_dialog`, `test_subscription_multinode.py`, `_FakeProc`, `CardActiveServer`, `test_subscription_ui_and_management_flow`, `prepare_file_dialog_theme`, `humanize_error`, `test_about_update_check.py`?**
  _High betweenness centrality (0.184) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `M3Theme` (e.g. with `_mock_system_tray_and_elevation()` and `ColorPickerDialogTest`) actually correct?**
  _`M3Theme` has 13 INFERRED edges - model-reasoned connections that need verification._
- **What connects `socksicle`, `Material Design Symbols`, `MIT License` to the rest of the system?**
  _83 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Server` be split into smaller, more focused modules?**
  _Cohesion score 0.05970149253731343 - nodes in this community are weakly interconnected._
- **Why does `M3Theme` connect `M3Theme` to `pytest`, `test_lan_proxy.py`, `ping.py`, `Animation and Stylesheets`, `set_language`, `message_box.py`, `MessageBox`, `AddRoutingRuleDialog`, `Virtual Server Lists`, `UpdateDialog`, `test_routing.py`, `startup_utils.py`, `ScreenAbout`, `screen_about.py`, `Routing Profile Management`, `Tray and Overlay Widgets`, `Color Picker`, `RoutingExportDialog`, `Server Row Rendering`, `Header TUN Controls`, `Routing Profile Controls`, `theme_transition.py`, `Routing Screen Persistence`, `Server Import Dialog`, `Experimental Power Button`, `get_portal_accent_color`, `Dashboard Traffic and Multihop`, `TaskbarView`, `Routing List Virtualization`, `Ping List Reordering`, `Multihop Selection`, `Routing Import Dialog`, `Traffic Speed Display`, `Ping Animation Tests`, `Profile Name Dialog`, `test_theme.py`, `test_twinsock.py`, `Shared Test Fixtures`, `.apply_theme`, `test_multihop.py`, `server_list_panel.py`, `pytest`, `SegmentedPillBar`, `theme.py`, `RoutingRule`, `._build_appearance`, `.apply_theme`, `server_model.py`, `test_subscription_ui_and_management_flow`, `prepare_file_dialog_theme`, `.__init__`, `test_about_update_check.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `Server` (e.g. with `ResolveEngineRoutingTest` and `TestHysteria2LinkParser`) actually correct?**
  _`Server` has 22 INFERRED edges - model-reasoned connections that need verification._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.04921165790731008 - nodes in this community are weakly interconnected._