# Graph Report - Socksicle  (2026-12-19)

## Corpus Check
- 198 files · ~194,261 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 2, .graphify-bak 1, .policy 1)

## Summary
- 4419 nodes · 11511 edges · 219 communities (114 shown, 105 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1061 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `80712fcb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Server
- start_linux_death_guard
- lan_utils.py
- ConnectionManager
- server_identity
- ping.py
- pyside6_qtcore
- set_language
- server_list_panel.py
- Proxy Link Parsing
- message_box.py
- XrayEngine
- Settings and Server Sorting
- os
- updater.py
- MessageBox
- AddRoutingRuleDialog
- RoundedWindow
- EditSubscriptionDialog
- KillSwitchManager
- Virtual Server Lists
- UpdateDialog
- icon_resolver.py
- startup_utils.py
- test_xray_configs.py
- message_box_types.py
- ScreenAbout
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
- base.py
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
- Desktop Notifications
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
- Dashboard Traffic and Multihop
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
- Traffic Speed Display
- Toggle Switch Motion
- Tray Pause Tests
- Virtual Server Groups
- TunToggleBar
- Ping Animation Tests
- Profile Name Dialog
- Windows Job Objects
- SubscriptionManager
- test_theme.py
- ProxyProtocol
- Telemetry Card
- Material Scroll Area
- OptionCard
- Server Filter Tabs
- main_window.py
- Shared Test Fixtures
- read_portal_setting
- theme.py
- Connection Logs
- Desktop Features and Security
- WavyLinearProgressBar
- test_shadowsocks_parser.py
- geo_utils.py
- M3Theme
- Tray Menu Tests
- Circular Avatar Cache
- tr
- icons.py
- grant_tun_capabilities
- pytest
- SlideDeck
- SegmentedPillBar
- Animated Avatar
- test_routing.py
- CardActiveServer
- ExpressiveStack
- ._setup_ui
- Scrollbar Overlay
- get_config_dir
- Third-party Licensing
- QColor
- Connection Thread Dispatch
- Ping Reorder Motion
- .auto_import_from_clipboard
- async_ping_server_job
- Desktop Engineering Guidelines
- Dashboard Screenshot
- RoutingRuleRow
- download_archive
- install_native_handlers
- GroupReveal
- ServerListPanel
- SignalBarsView
- test_ping.py
- ThemeSwatchButton
- singbox_engine.py
- Privacy and Subscriptions
- Windows OTA Updates
- _SmoothTile
- SquircleIconWidget
- Hardware ID Field
- About Screen Preview
- Settings Screen Preview
- test_twinsock.py
- configure_window
- get_linux_wallpaper_accent_color
- hct.py
- multihop_colors.py
- SingBoxControlAPI
- Traffic Direction Arrows
- ChevronView
- Wintun Permissions
- DislikeAnalyzer
- _LegalTextEdit
- Connection Toggle Shortcut
- test_subscription_oversize_and_dns_errors
- _FakeProc
- humanize_error
- ExitCodeTest
- Settings Card Spacing
- NoConsoleStreamTest
- _Socks5TestServer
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
- SingleInstanceLockTest
- _QuicPingProtocol
- _SettingsComboBox
- ProxyPingJob
- _RawListener
- test_classic_motion.py
- pathlib
- test_clash_traffic_monitor_handles_closed_fp_attribute_error
- _stub_public_dns

## God Nodes (most connected - your core abstractions)
1. `tr()` - 295 edges
2. `M3Theme` - 159 edges
3. `Server` - 140 edges
4. `RoundedWindow` - 121 edges
5. `SettingsScreen` - 100 edges
6. `ProxyProtocol` - 98 edges
7. `MessageBox` - 90 edges
8. `ConnectionManager` - 89 edges
9. `SingBoxEngine` - 68 edges
10. `ServerListPanel` - 66 edges

## Surprising Connections (you probably didn't know these)
- `proceed()` --calls--> `tr()`  [EXTRACTED]
  tests/test_subscription_fetch.py → utils/i18n.py
- `test_http_consent_does_not_authorize_lan_dns_or_link_local()` --calls--> `parse_subscription()`  [EXTRACTED]
  tests/test_subscription_fetch.py → utils/subscription_store.py
- `AddRoutingRuleDialog` --uses--> `RoutingRule`  [INFERRED]
  ui/add_routing_rule_dialog.py → utils/routing_rules.py
- `RoutingVirtualizer` --uses--> `RoutingRule`  [INFERRED]
  ui/routing_virtualizer.py → utils/routing_rules.py
- `RoutingRuleRow` --uses--> `RoutingRule`  [INFERRED]
  ui/screen_routing.py → utils/routing_rules.py

## Import Cycles
- 2-file cycle: `utils/routing_profiles.py -> utils/routing_rules.py -> utils/routing_profiles.py`

## Communities (219 total, 105 thin omitted)

### Community 0 - "Server"
Cohesion: 0.06
Nodes (23): _qapp_available(), TestHysteria2LinkParser, TestSingBoxHysteria2Config, TestServerModelRoundTrip, test_singbox_config_includes_routing_rules(), _flat_names(), test_expired_selection_keeps_connected_server(), test_hotswap_xhttp_shows_info_dialog() (+15 more)

### Community 1 - "start_linux_death_guard"
Cohesion: 0.09
Nodes (7): LinuxDeathGuardTest, launcher(), _qapp_available(), LinuxDeathGuard, _resolve_guard_cmd(), start_linux_death_guard(), stop_linux_death_guard()

### Community 2 - "lan_utils.py"
Cohesion: 0.19
Nodes (8): test_build_socks5_uri_and_password_generation(), test_lan_ip_discovery_filters_loopback_linklocal_and_tun(), build_socks5_uri(), generate_lan_password(), get_lan_ips(), _is_usable_lan_ipv4(), _lan_preference_key(), _probe_default_route_ip()

### Community 3 - "ConnectionManager"
Cohesion: 0.05
Nodes (22): test_connect_disconnect_updates_the_ui(), ConnectionManagerApplySettingsTest, ConnectionManagerDisconnectTest, ConnectionManagerInitTest, ConnectionManagerPingTest, ConnectionManagerProbeTest, ConnectionManagerSwitchEngineTest, ConnectionManagerToggleSerializationTest (+14 more)

### Community 4 - "server_identity"
Cohesion: 0.11
Nodes (6): test_dashboard_has_no_summary_or_ip_even_with_saved_card_options(), test_tun_linux_grant_capabilities_success_and_failure(), test_ctrl_r_refreshes_selected_subscription(), _PauseRequest, valid_multihop_pair(), server_identity()

### Community 5 - "ping.py"
Cohesion: 0.12
Nodes (15): test_async_socks5_probes(), async_direct_http_ping(), async_direct_quic_ping(), async_http_ping_via_socks5_once(), async_ping_all(), _run_probe(), async_socks5_proxy_ready(), async_tcp_connect_ping_via_socks5() (+7 more)

### Community 6 - "pyside6_qtcore"
Cohesion: 0.07
Nodes (6): test_experiment_gate_does_not_replace_saved_window_geometry(), test_shortcuts_registered_on_main_window(), get_file_dialog_style(), prepare_file_dialog_theme(), set_role(), set_button_icon()

### Community 7 - "set_language"
Cohesion: 0.06
Nodes (21): _format_signature(), _restore_language(), test_i18n_catalogs_integrity(), test_live_language_switch_retranslates_open_settings_and_navigation(), test_lookup_fallbacks_and_plural_rules(), _used_tr_keys(), test_expiry_display_distinguishes_unlimited_expired_and_partial_days(), test_bad_refresh_keeps_last_success_and_defers_next_retry() (+13 more)

### Community 8 - "server_list_panel.py"
Cohesion: 0.06
Nodes (5): ElidedLabel, GroupHeaderCard, _solid_icon(), create_or_update_group_card(), WidgetPool

### Community 9 - "Proxy Link Parsing"
Cohesion: 0.07
Nodes (27): _b64_encode(), _b64_encode_json(), TestFromLinkBackwardCompat, TestOptimizations, TestParseHysteria2Link, TestParseTrojanLink, TestParseTuicLink, TestParseVlessLink (+19 more)

### Community 10 - "message_box.py"
Cohesion: 0.08
Nodes (26): test_apply_hyprland_window_rules(), test_configure_main_window_floating(), test_configure_main_window_tiling(), test_default_window_size_scales_for_desktop_and_compact(), test_floating_desktops(), test_get_resize_edge(), test_hyprland_reload_restores_main_window_float(), test_override_env() (+18 more)

### Community 11 - "XrayEngine"
Cohesion: 0.07
Nodes (15): CheckLocalPortTest, EngineBinaryDiscoveryAndUsabilityTest, EngineMetadataAndTargetTest, EngineTypeTest, _magic_for_this_platform(), _make_file(), _qapp_available(), EngineIntegrationTest (+7 more)

### Community 13 - "os"
Cohesion: 0.08
Nodes (24): CleanupTest, _free_port(), importlib_rmtree(), MarkerTest, ProcessLivenessPlatformTest, _sleep_proc(), cleanup_stale_engines(), _is_zombie() (+16 more)

### Community 14 - "updater.py"
Cohesion: 0.09
Nodes (26): build_bundle(), main(), exact_version(), module_files(), parse_manifest(), runtime_id(), safe_child(), sha256_file() (+18 more)

### Community 15 - "MessageBox"
Cohesion: 0.07
Nodes (3): MessageBox, apply_button_style(), ButtonRole

### Community 16 - "AddRoutingRuleDialog"
Cohesion: 0.12
Nodes (4): test_add_routing_rule_dialog(), test_add_routing_rule_dialog_action_bar(), AddRoutingRuleDialog, _create_input()

### Community 17 - "RoundedWindow"
Cohesion: 0.06
Nodes (7): test_experiment_hidden_at_start_even_if_saved(), test_sub_update_failed_modal_suppression(), test_ctrl_r_suppressed_when_focus_in_line_edit(), test_main_window_server_sort_and_ping_finished(), test_window_show_and_activate(), RoundedWindow, show_singbox_outdated()

### Community 19 - "KillSwitchManager"
Cohesion: 0.08
Nodes (14): _NetshResult, test_clean_stale_linux_without_root_warns(), test_clean_stale_windows_without_admin(), test_killswitch_basics_and_admin_check(), test_killswitch_cleanup_and_encoding_safety(), test_killswitch_linux_nftables_lifecycle_and_rollback(), test_killswitch_windows_failure_safeties(), test_killswitch_windows_lifecycle_and_multinode() (+6 more)

### Community 20 - "Virtual Server Lists"
Cohesion: 0.15
Nodes (10): _qapp_available(), test_grouped_search_filters_each_group_once(), test_server_row_reuses_text_without_country_tiles(), test_shared_fonts_across_animated_radio_buttons(), test_virtualization_ping_result_updates_when_scrolled_into_view(), test_virtualization_rebinds_only_rows_entering_the_window(), track(), test_virtualization_scrolling_updates_visible_window() (+2 more)

### Community 21 - "UpdateDialog"
Cohesion: 0.13
Nodes (6): test_update_dialog_falls_back_to_official_installer_on_verification_error(), test_update_dialog_prepares_helper_then_uses_normal_shutdown(), _DeltaDownloadJob, _DeltaDownloadWorker, _GitUpdateJob, UpdateDialog

### Community 22 - "icon_resolver.py"
Cohesion: 0.11
Nodes (11): test_favicon_cache_dir_isolation_and_getattr(), test_render_squircle_pixmap(), _FaviconFetchWorker, get_favicon_cache_dir(), get_installed_applications(), __getattr__(), _parse_desktop_file(), render_squircle_pixmap() (+3 more)

### Community 23 - "startup_utils.py"
Cohesion: 0.04
Nodes (41): _apply_platform_style(), main(), parse_args(), run_base_test(), _show_update_result(), CLIMinimizedTest, _run_main(), test_platform_admin_and_elevation() (+33 more)

### Community 24 - "test_xray_configs.py"
Cohesion: 0.09
Nodes (16): _FakeServer, _qapp_available(), XrayDnsAndProtocolTest, XrayFullConfigTest, XraySSAndTrojanConfigTest, XrayStreamSettingsTest, XrayVlessConfigTest, XrayVmessConfigTest (+8 more)

### Community 25 - "message_box_types.py"
Cohesion: 0.12
Nodes (6): BadgeWidget, get_card_stylesheet(), get_icon_style(), Icon, _parse_badge_color(), resolve_theme()

### Community 26 - "ScreenAbout"
Cohesion: 0.14
Nodes (9): test_app_version_does_not_probe_cwd(), test_screen_about_full_flow(), test_update_dialog_renders_markdown_and_screen_about_integration(), _make_line_pixmap(), _rgba_css(), ScreenAbout, get_real_app_version(), format_v() (+1 more)

### Community 27 - "screen_about.py"
Cohesion: 0.09
Nodes (11): test_system_info_and_device_name_retrieval(), format_legal_html(), LegalDialog, load_legal_text(), apply_m3_scrollbar(), get_m3_scrollbar_stylesheet(), Contributor, get_real_hwid() (+3 more)

### Community 28 - "Routing Profile Management"
Cohesion: 0.09
Nodes (29): test_delete_routing_profile(), test_export_and_import_all_profiles_bundle(), test_export_and_import_single_profile(), test_list_and_get_active_profiles(), test_rename_routing_profile(), test_switch_routing_profile(), test_import_routing_corrupt_json(), test_import_routing_invalid_data_types() (+21 more)

### Community 30 - ".start"
Cohesion: 0.06
Nodes (12): test_singbox_engine_get_clash_api_info(), PdeathsigAndProcessLifecycleTest, ProxyEngineBaseTest, SecureConfigFileTest, SingBoxEngineTunCapabilitiesTest, test_linux_engine_starts_chain_with_both_nodes(), ConnectionFlowTest, test_tun_conflict_hint_and_parsing() (+4 more)

### Community 32 - "Color Picker"
Cohesion: 0.07
Nodes (4): ColorPickerDialogTest, ColorPickerDialog, _HueBar, _SVPlane

### Community 33 - "singbox_config.py"
Cohesion: 0.08
Nodes (21): _chain_config(), pair(), test_config_has_no_direct_or_single_hop_route(), test_ip_entry_needs_no_direct_dns(), test_linux_tun_chain_uses_native_redirect_without_bypass(), test_unsupported_expired_or_same_endpoint_fails_before_build(), test_wake_reconnect_keeps_both_roles(), SingBoxDnsServerTest (+13 more)

### Community 34 - "THP Subscription Processing"
Cohesion: 0.07
Nodes (12): test_thp_async_probe_and_queue(), test_thp_dns_cache_and_single_flight(), test_thp_dns_timeout_does_not_poison_cache(), test_thp_probe_sync_scenarios(), test_thp_sort_key_order(), fake_probe(), parse_target_endpoint(), ProbeQuality (+4 more)

### Community 35 - "test_smart_search.py"
Cohesion: 0.14
Nodes (13): test_combined_filters(), test_filter_by_country(), test_filter_by_ping(), test_filter_by_protocol(), test_filter_offline(), test_free_text_search_remains_functional(), test_parse_search_query_empty(), test_parse_smart_filters() (+5 more)

### Community 37 - "base.py"
Cohesion: 0.07
Nodes (19): EngineRegistryAndLookupTest, _qapp_available(), ResolveEngineRoutingTest, fake_check(), FindUsableBackendTest, _qapp_available(), get_real_core_engine(), check_local_port() (+11 more)

### Community 38 - "Test Workflow"
Cohesion: 0.06
Nodes (37): concurrency, cancel-in-progress, group, QT_QPA_PLATFORM, jobs, lint, test, permissions (+29 more)

### Community 40 - "._on_setting_value_changed"
Cohesion: 0.07
Nodes (8): main_win(), _qapp_available(), test_header_buttons_emit(), _click_event(), test_header_tun_badge_lifecycle_and_sync(), main_win(), HeaderBar, _reset()

### Community 41 - "subscription_store.py"
Cohesion: 0.06
Nodes (25): test_subscription_metadata_and_description(), _mock_resp(), _capture_req_urlopen(), _finish_subscription_batch(), _header(), test_http_client_exceptions_handled_gracefully(), test_installation_id_and_hwid_headers(), test_multinode_same_host_and_format_parsing() (+17 more)

### Community 42 - "Sing-box Outbound Transports"
Cohesion: 0.08
Nodes (24): _qapp_available(), SingBoxTransportTest, SingBoxTrojanConfigTest, SingBoxTuicConfigTest, SingBoxVlessConfigTest, SingBoxVmessConfigTest, _build_singbox_anytls_outbound(), _build_singbox_http_outbound() (+16 more)

### Community 43 - "Release Workflow"
Cohesion: 0.07
Nodes (31): name, runs-on, steps, name, runs-on, steps, jobs, build-linux (+23 more)

### Community 44 - "Routing Profile Controls"
Cohesion: 0.11
Nodes (7): test_routing_profile_bar_import_action_invalid_json(), test_routing_profile_bar_initialization(), test_routing_profile_bar_new_profile_action(), test_format_routing_error(), StandardButton, RoutingProfileBar, format_routing_error()

### Community 45 - "_generate_config"
Cohesion: 0.12
Nodes (7): _FakeServer, SingBoxPortsConfigTest, SingBoxSelectorActiveServerTest, SingBoxSSConfigTest, SingBoxTunConfigTest, SingBoxTunnelOptionsTest, _generate_config()

### Community 46 - "twinsock.py"
Cohesion: 0.11
Nodes (22): test_share_token_roundtrips_and_bundles(), test_vault_sealing_properties(), test_vault_tamper_and_legacy_handling(), _seal_subscription(), _b64url(), _b64url_decode(), decrypt_field(), decrypt_share() (+14 more)

### Community 47 - "test_server_sort.py"
Cohesion: 0.13
Nodes (16): _make_server(), test_sort_servers_by_alphabet(), test_sort_servers_by_country(), test_sort_servers_by_ping(), test_sort_servers_by_ping_tie_breaker(), test_sort_servers_by_protocol(), test_sort_servers_default(), test_subscription_groups_not_mixed() (+8 more)

### Community 48 - "Desktop Notifications"
Cohesion: 0.23
Nodes (5): _qapp_available(), test_notification_manager_all_types_enabled(), test_notification_manager_individual_toggles(), test_notification_manager_master_disabled(), NotificationManager

### Community 49 - "VLESS Links"
Cohesion: 0.14
Nodes (15): test_generate_singbox_vless_outbounds(), test_generate_xray_vless_outbounds(), test_parse_vless_variants_and_invalid_inputs(), test_round_trip_export_and_parse(), test_to_server_and_from_server_bridge(), _default_alpn(), effective_sni(), export_vless_url() (+7 more)

### Community 51 - "test_single_instance.py"
Cohesion: 0.10
Nodes (10): SingleInstanceLockTest, test_notify_nonexistent_server_fails_cleanly(), test_server_and_client_notification(), test_setup_single_instance_server_registers_about_to_quit(), test_setup_single_instance_server_without_qapp(), acquire_single_instance_lock(), get_single_instance_name(), notify_running_instance() (+2 more)

### Community 52 - "Routing Screen Persistence"
Cohesion: 0.15
Nodes (8): test_migration_empty_settings(), test_migration_legacy_flat_config_to_default_profile(), test_routing_screen_rule_deletion_isolated(), RoutingScreenView, ensure_routing_profiles(), get_profile_rules(), save_section_rules(), load_routing_rules()

### Community 53 - "Clash Traffic Monitoring"
Cohesion: 0.09
Nodes (4): test_clash_traffic_monitor_handles_timeout_then_data(), test_clash_traffic_monitor_streams_and_stops(), on_traffic(), ClashTrafficMonitor

### Community 54 - "Floating Action Buttons"
Cohesion: 0.07
Nodes (6): fluid_easing(), spatial_easing(), FloatingAddButton, FloatingButton, FloatingSearchButton, _mix()

### Community 55 - "Server Import Dialog"
Cohesion: 0.09
Nodes (3): test_show_add_dialog_adds_server(), test_add_server_dialog_hints_tws3(), AddServerDialog

### Community 56 - "SlideContainer"
Cohesion: 0.17
Nodes (3): test_slide_container_sizing_and_transitions(), SlideContainer, _on_done()

### Community 58 - "test_subscription_fetch.py"
Cohesion: 0.06
Nodes (21): _sized_resp(), test_continue_imports_explicit_lan_subscription_once(), proceed(), respond(), test_http_consent_does_not_authorize_lan_dns_or_link_local(), test_http_consent_still_blocks_nonpublic_hosts(), test_http_import_requires_one_time_consent(), respond() (+13 more)

### Community 59 - "Native Startup Events"
Cohesion: 0.12
Nodes (6): _make_msg(), __new__(), test_tray_and_power_native_filters(), LinuxDBusPowerNetworkFilter, _subscribe_dbus_signal(), TrayAndPowerFilter

### Community 61 - "Dashboard Traffic and Multihop"
Cohesion: 0.20
Nodes (3): test_screen_main_traffic_widget_setting_toggle(), test_conditional_badge_tracks_status_without_empty_space(), ScreenMain

### Community 62 - "TaskbarView"
Cohesion: 0.14
Nodes (3): test_keyboard_nav_and_search_respect_reduced_motion(), test_ctrl_f_search_toggle_and_focus(), TaskbarView

### Community 63 - "Linux Installer"
Cohesion: 0.23
Nodes (21): choose_variant(), die(), download(), human_size(), info(), install_app(), install_source(), installed_variant() (+13 more)

### Community 64 - "Routing List Virtualization"
Cohesion: 0.21
Nodes (8): _make_rules(), test_virtualizer_apply_theme(), test_virtualizer_empty_list(), test_virtualizer_interactions_and_events(), test_virtualizer_large_list_slicing_and_geometry(), test_virtualizer_row_recycling_and_pool(), test_virtualizer_small_list_no_spacers(), RoutingVirtualizer

### Community 65 - "Dependabot Configuration"
Cohesion: 0.09
Nodes (21): patterns, prefix, prefix-development, default-days, actions, python-minor-patch, patterns, update-types (+13 more)

### Community 66 - "Main Power Button"
Cohesion: 0.17
Nodes (3): test_power_click_cancel_and_hide(), test_reduced_motion_classic_controls(), HeroPowerButton

### Community 68 - "Ping List Reordering"
Cohesion: 0.14
Nodes (3): PingReorder, _Row, row_identity()

### Community 70 - "subscription_fetch.py"
Cohesion: 0.10
Nodes (15): test_is_cross_origin(), test_resolve_public_ip_literal_and_private(), _BlockedSubscription, _create_ssl_context(), _effective_port(), _is_cross_origin(), open_safe_request(), _PinnedHTTPHandler (+7 more)

### Community 71 - ".apply_theme"
Cohesion: 0.11
Nodes (5): test_settings_screen_card_routing_theme(), test_settings_screen_routing_section(), test_settings_screen_sort_combo(), HubRow, _style_beta_badge()

### Community 72 - "Multihop Selection"
Cohesion: 0.18
Nodes (17): item_by_key(), node(), test_alt_click_selects_and_clears_without_touching_live_connection(), test_alt_on_ping_animation_surface_does_not_dispatch_ordinary_click(), test_alt_x_clears_prepared_pair(), test_configure_shortcut_is_gone_and_status_badge_is_not_an_action(), test_connect_rechecks_both_hops_for_xray_bridge(), test_draft_dialog_does_not_offer_live_connection_swap() (+9 more)

### Community 74 - "Traffic Speed Display"
Cohesion: 0.21
Nodes (6): _app(), test_format_speed_units(), test_screen_main_traffic_widget_visibility_and_position(), test_traffic_speed_widget_updates_and_resets(), TrafficSpeedWidget, format_speed()

### Community 75 - "Toggle Switch Motion"
Cohesion: 0.10
Nodes (3): test_switch_handles_rapid_second_click(), AnimatedToggleSwitch, _lerp_color()

### Community 76 - "Tray Pause Tests"
Cohesion: 0.12
Nodes (4): pause_context(), test_kill_switch_blocks_pause_and_never_touches_rules(), test_tray_pause_uses_exact_active_server_even_if_other_row_selected(), test_unavailable_target_cancels_pause_without_changing_servers()

### Community 79 - "Ping Animation Tests"
Cohesion: 0.15
Nodes (8): _FakeBatchJob, _make_window(), _qapp_available(), _srv(), test_main_window_reentry_guards(), test_panel_ping_all_flow_and_hidden_row(), __init__(), test_ping_result_matches_by_identity_across_rebind()

### Community 81 - "Windows Job Objects"
Cohesion: 0.18
Nodes (7): WinJobTest, assign_process_to_job(), get_engine_job_object(), _get_kernel32(), _IO_COUNTERS, _JOBOBJECT_BASIC_LIMIT_INFORMATION, _JOBOBJECT_EXTENDED_LIMIT_INFORMATION

### Community 82 - "SubscriptionManager"
Cohesion: 0.10
Nodes (11): _link(), test_subscription_add_remote_title_and_deduplication(), test_subscription_update_remote_title_and_custom_overrides(), test_subscription_import_drops_insecure_flag(), test_subscription_pinned_cert_does_not_disable_singbox_tls(), test_subscription_fetch_and_manager_errors(), _drop_untrusted_insecure(), SubscriptionManager (+3 more)

### Community 83 - "test_theme.py"
Cohesion: 0.12
Nodes (13): M3ThemeTest, test_amoled_palette_is_pure_monochrome(), test_custom_seed_resolution(), test_dominant_color_extraction(), test_hct_blue_seed_keeps_its_hue_in_palette(), test_hct_matches_material_reference(), test_matugen_import_harmonization_and_status_tokens(), test_yellow_and_gold_seed_preserves_chroma() (+5 more)

### Community 84 - "ProxyProtocol"
Cohesion: 0.09
Nodes (24): test_singbox_tun_custom_dns(), test_xray_custom_dns(), test_xray_rejects_dot_dns(), _sample_server(), test_lan_ip_discovery_prefers_default_route_ip(), test_singbox_and_xray_reject_invalid_lan_config(), test_singbox_lan_inbound_disabled_noauth_and_auth(), test_xray_lan_inbound_noauth_and_auth() (+16 more)

### Community 89 - "main_window.py"
Cohesion: 0.06
Nodes (14): test_ctrl_r_when_no_subscriptions(), motion_enabled(), BottomFadeOverlay, NotificationType, build_app_stylesheet(), apply_theme_tokens(), lerp_color_hex(), lerp_theme_tokens() (+6 more)

### Community 90 - "Shared Test Fixtures"
Cohesion: 0.14
Nodes (8): _disable_sub_auto_update(), _drain_qt_threadpool(), _forbid_privileged_commands(), guarded(), _isolate_app_config_dir(), main_win(), _mock_system_tray_and_elevation(), qapp()

### Community 92 - "theme.py"
Cohesion: 0.21
Nodes (6): _harmonize_hue(), tone(), _palette_tone(), _piecewise_value(), _rotated_hue(), _sanitize_degrees()

### Community 94 - "Desktop Features and Security"
Cohesion: 0.19
Nodes (13): MPL-2.0, Local profile data, LAN Proxy Gateway, Local SOCKS5 and HTTP proxy, Material 3, Routing profiles, Socksicle на русском, Socksicle Desktop (+5 more)

### Community 96 - "test_shadowsocks_parser.py"
Cohesion: 0.23
Nodes (9): _b64_encode(), _make_aead2022_link(), _make_legacy_link(), _make_sip002_link(), test_sip008_json_parsing_and_security(), test_ss_parser_plugins_and_decoding(), decode_ss_link(), _parse_plugin() (+1 more)

### Community 97 - "geo_utils.py"
Cohesion: 0.16
Nodes (14): FakeSocket, _response(), test_parser_reads_valid_responses(), test_parser_rejects_errors_and_malformed_input(), test_parser_sets_socket_timeout(), test_parser_trims_body_to_content_length(), _drain_trailers(), fetch_ip_info_via_proxy() (+6 more)

### Community 98 - "M3Theme"
Cohesion: 0.07
Nodes (19): test_settings_screen_lan_section_and_qr_dialog(), test_settings_screen_notifications_hub_and_navigation(), test_settings_screen_notifications_toggles_and_live_values(), test_routing_screen_dynamic_live_height_updates(), _qapp_available(), test_appearance_scale_control_persists_value(), test_appearance_section_theme_spec_and_swatches(), test_connection_section_engine_and_dns_combos() (+11 more)

### Community 99 - "Tray Menu Tests"
Cohesion: 0.13
Nodes (7): _menu_texts(), _walk(), _qapp_available(), test_collapse_toggle_does_not_rebuild_tray_menu(), test_subscription_update_rebuilds_tray_menu(), test_tray_connect_to_unknown_server_is_noop(), test_tray_disconnect_action_requests_disconnect()

### Community 101 - "tr"
Cohesion: 0.11
Nodes (6): FailureDialogTest, show_lan_qr_dialog(), _copy_uri(), tr(), get_primary_lan_ip(), format_traffic()

### Community 102 - "icons.py"
Cohesion: 0.09
Nodes (10): _toggle_desc(), app_icon(), clear_cache(), icon(), pixmap(), resolve_group_icon(), set_label_icon(), svg_file() (+2 more)

### Community 103 - "grant_tun_capabilities"
Cohesion: 0.06
Nodes (26): test_check_tun_capabilities(), test_files_match(), test_get_log_dir_is_inside_config_dir_on_linux(), test_grant_tun_capabilities_and_polkit(), test_grant_tun_capabilities_copies_from_read_only_appimage(), test_grant_tun_capabilities_syncs_from_appdir_when_passed_config_path(), test_grant_tun_capabilities_updates_when_sha256_differs_same_size(), test_grant_tun_capabilities_windows_missing_statvfs() (+18 more)

### Community 104 - "pytest"
Cohesion: 0.07
Nodes (33): _release_response(), test_about_button_checks_selected_channel(), test_windows_transaction_keeps_or_restores_correct_files(), wait_for(), windows_host(), _fake_runtime(), _make_fake_resp(), _synthetic_release() (+25 more)

### Community 106 - "SegmentedPillBar"
Cohesion: 0.23
Nodes (3): test_segmented_pill_bar(), test_segmented_pill_bar_rapid_clicks(), SegmentedPillBar

### Community 108 - "test_routing.py"
Cohesion: 0.06
Nodes (35): _qapp_available(), test_routing_profile_bar_export_actions(), test_routing_profile_bar_import_action_success(), test_routing_screen_view_with_profile_bar_integration(), test_create_and_clone_routing_profile(), test_get_profile_rules(), test_save_and_load_routing_rules_active_profile_sync(), _qapp_available() (+27 more)

### Community 113 - "get_config_dir"
Cohesion: 0.05
Nodes (20): _make_getcap_output(), fake_run(), TestBuildConfig, TestCapabilities, TestDaemon, TestPreMatchRules, TestWriteConfig, build_config() (+12 more)

### Community 114 - "Third-party Licensing"
Cohesion: 0.22
Nodes (10): GPL-3.0, Material Design Symbols, MIT License, PySide6 and Qt 6, Third-party licenses, Лицензии стороннего ПО, Acceptable use, Terms of service (+2 more)

### Community 115 - "QColor"
Cohesion: 0.15
Nodes (4): _coerce_seed(), get_portal_accent_color(), _parse_portal_accent_color(), _unwrap_dbus_variant()

### Community 116 - "Connection Thread Dispatch"
Cohesion: 0.12
Nodes (4): test_connection_dispatch_and_threading_contract(), _PauseJob, _ShutdownJob, _ToggleJob

### Community 117 - "Ping Reorder Motion"
Cohesion: 0.40
Nodes (7): prepare(), respond(), test_actually_reorders_and_click_tracks_painted_row(), test_keyboard_and_results_pending_choose_current_row(), test_offscreen_reorder_keeps_active_widgets(), test_reduced_motion_and_non_ping_sort(), test_virtualized_scroll_and_filter_interrupt()

### Community 118 - ".auto_import_from_clipboard"
Cohesion: 0.20
Nodes (4): test_ctrl_v_auto_import_empty_clipboard(), test_ctrl_v_auto_import_valid_server(), test_ctrl_v_inside_line_edit_performs_paste_without_import(), test_ctrl_v_switches_to_main_tab_when_on_settings()

### Community 119 - "async_ping_server_job"
Cohesion: 0.18
Nodes (7): test_async_hysteria2_falls_back_to_tcp_when_quic_fails(), _run(), test_async_ping_all_checks_proxy_ready_once_per_batch(), test_async_ping_server_job_bounded_by_eff_timeout(), _ping_one(), async_ping_server_job(), _extract_server_info()

### Community 120 - "Desktop Engineering Guidelines"
Cohesion: 0.25
Nodes (6): Desktop engineering rules, Graphify code navigation, Proxy DNS routing, Contributing, Offscreen Qt tests, HTTPS subscriptions

### Community 121 - "Dashboard Screenshot"
Cohesion: 0.22
Nodes (9): Search magnifier, Speedometer dial, World map globe, Speed gauge, Home tab, Disconnected proxy and TUN switch, Server protocol and latency, Socksicle server list (+1 more)

### Community 123 - "download_archive"
Cohesion: 0.31
Nodes (7): _copy_body(), download_archive(), advance(), content_length(), fetch(), opened(), sequential()

### Community 124 - "install_native_handlers"
Cohesion: 0.20
Nodes (3): test_excepthook_and_sigint_handlers(), install_excepthook(), setup_sigint_handler()

### Community 128 - "test_ping.py"
Cohesion: 0.10
Nodes (14): _auto_cleanup_ping_servers(), _Socks5RateLimitedServer, test_async_ping_all_direct_by_default_ignores_socks5(), test_http_ping_handles_429_rate_limit(), test_http_probe_status_line_validation(), test_parse_ping_url_rejects_invalid_input(), test_parse_ping_url_variants(), test_ping_http_responses_and_failures() (+6 more)

### Community 130 - "singbox_engine.py"
Cohesion: 0.06
Nodes (22): test_get_singbox_version_no_binary(), test_get_singbox_version_parses_stdout(), test_get_singbox_version_unknown_on_failure(), test_is_singbox_version_supported(), test_parse_singbox_version_invalid(), test_parse_singbox_version_supported_formats(), _completed(), _conflict_manager() (+14 more)

### Community 132 - "Privacy and Subscriptions"
Cohesion: 0.29
Nodes (7): External subscription updates, Local installation ID, Network traffic no-logs policy, Privacy policy, Voluntary diagnostic sharing, Политика конфиденциальности, Independent subscription providers

### Community 133 - "Windows OTA Updates"
Cohesion: 0.29
Nodes (4): Update rollback, utils.ota_bundle, Windows modular OTA, GitHub Releases

### Community 137 - "About Screen Preview"
Cohesion: 0.33
Nodes (6): About information tab, Device and core versions, Socksicle About screen, Support logs, TwinSock key for tws3 links, Purple Socksicle emblem

### Community 138 - "Settings Screen Preview"
Cohesion: 0.33
Nodes (6): Settings gear tab, Appearance and notifications, Connection and routing, Ping and subscription settings, Socksicle settings screen, Tunnel and LAN proxy

### Community 139 - "test_twinsock.py"
Cohesion: 0.13
Nodes (10): _ss_link(), test_export_import_and_file_safety(), test_save_settings_is_atomic_and_handles_oserror(), test_share_key_generation_and_persistence(), test_share_token_edge_cases_and_tampering(), test_subscription_and_secret_fields_sealing(), vault_env(), ServerManager (+2 more)

### Community 140 - "configure_window"
Cohesion: 0.14
Nodes (7): _build_qr_overlay_dialog(), mousePressEvent(), paintEvent(), _qr_image(), show_server_qr_dialog(), configure_window(), find_overlay_target()

### Community 141 - "get_linux_wallpaper_accent_color"
Cohesion: 0.25
Nodes (4): _detect_linux_wallpaper_path(), get_linux_wallpaper_accent_color(), _get_preferred_scheme_type(), _normalize_matugen_scheme_type()

### Community 142 - "hct.py"
Cohesion: 0.31
Nodes (8): test_hct_to_rgb_gamut_and_round_trip(), _default_viewing_conditions(), hct_to_rgb(), _lstar_from_y(), _matmul(), _ViewingConditions, _xyz_from_jch(), _y_from_lstar()

### Community 143 - "multihop_colors.py"
Cohesion: 0.32
Nodes (3): _exit_palette(), _hct(), role_colors()

### Community 147 - "Wintun Permissions"
Cohesion: 0.40
Nodes (5): Wintun License, TUN permissions, Linux Polkit authorization, System-wide TUN, Wintun

### Community 151 - "test_subscription_oversize_and_dns_errors"
Cohesion: 0.11
Nodes (5): _refusing_open(), mock_open(), test_subscription_manager_sends_stable_installation_hwid(), test_subscription_oversize_and_dns_errors(), test_subscription_ssrf_and_ip_validation()

### Community 158 - "_Socks5TestServer"
Cohesion: 0.16
Nodes (5): _Socks5TestServer, test_async_batch_ping_job_execution_and_options(), test_async_ping_jobs_and_batch(), test_async_ping_server_job_silent_socks_bounded_by_single_timeout(), AsyncBatchPingJob

### Community 207 - ".test_port_availability_and_selection"
Cohesion: 0.18
Nodes (4): FreePortTest, pick_free_port(), port_available(), wait_for_port_available()

### Community 208 - "_StartOkEngine"
Cohesion: 0.10
Nodes (5): main_win(), _qapp_available(), _StartOkEngine, test_killswitch_async_execution_and_reporting(), test_killswitch_async_race_conditions()

### Community 220 - "ProxyPingJob"
Cohesion: 0.28
Nodes (3): test_disconnect_cancels_inflight_geo_and_ping_token(), test_proxy_ping_job(), ProxyPingJob

### Community 221 - "_RawListener"
Cohesion: 0.17
Nodes (5): _RawListener, test_async_direct_http_ping_headers_and_failure(), _run(), test_async_direct_pings(), async_direct_tcp_ping()

### Community 226 - "pathlib"
Cohesion: 0.09
Nodes (8): LinuxPathTest, WindowsPathTest, test_connecting_animation_and_status(), test_engine_setting_selection_and_transitions(), test_opening_search_keeps_main_page_scroll(), test_platform_elevation_and_killswitch_rules(), test_quit_app_hides_ui_immediately_and_cleans_up_off_thread(), test_base_test_exit_status_and_no_real_startup()

## Knowledge Gaps
- **83 isolated node(s):** `socksicle`, `Material Design Symbols`, `MIT License`, `PySide6 and Qt 6`, `Acceptable use` (+78 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1537 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **105 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tr()` connect `tr` to `Server`, `ConnectionManager`, `server_identity`, `pyside6_qtcore`, `set_language`, `server_list_panel.py`, `Proxy Link Parsing`, `message_box.py`, `XrayEngine`, `Settings and Server Sorting`, `os`, `updater.py`, `MessageBox`, `AddRoutingRuleDialog`, `RoundedWindow`, `EditSubscriptionDialog`, `KillSwitchManager`, `UpdateDialog`, `startup_utils.py`, `test_xray_configs.py`, `message_box_types.py`, `ScreenAbout`, `screen_about.py`, `Routing Profile Management`, `Proxy Engine Lifecycle`, `.start`, `Tray and Overlay Widgets`, `Color Picker`, `singbox_config.py`, `RoutingExportDialog`, `base.py`, `Server Row Rendering`, `._on_setting_value_changed`, `subscription_store.py`, `Routing Profile Controls`, `_generate_config`, `Desktop Notifications`, `Floating Taskbar`, `Routing Screen Persistence`, `Floating Action Buttons`, `Server Import Dialog`, `test_subscription_fetch.py`, `Animated Radio Buttons`, `Dashboard Traffic and Multihop`, `TaskbarView`, `subscription_fetch.py`, `.apply_theme`, `Multihop Selection`, `Routing Import Dialog`, `TunToggleBar`, `Profile Name Dialog`, `SubscriptionManager`, `ProxyProtocol`, `Telemetry Card`, `Server Filter Tabs`, `main_window.py`, `Connection Logs`, `M3Theme`, `icons.py`, `pytest`, `test_routing.py`, `CardActiveServer`, `._setup_ui`, `RoutingRuleRow`, `ServerListPanel`, `ThemeSwatchButton`, `singbox_engine.py`, `test_twinsock.py`, `configure_window`, `ChevronView`, `humanize_error`, `.__init__`, `_StartOkEngine`, `pathlib`?**
  _High betweenness centrality (0.196) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `M3Theme` (e.g. with `ColorPickerDialogTest` and `M3ThemeTest`) actually correct?**
  _`M3Theme` has 12 INFERRED edges - model-reasoned connections that need verification._
- **What connects `socksicle`, `Material Design Symbols`, `MIT License` to the rest of the system?**
  _83 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Server` be split into smaller, more focused modules?**
  _Cohesion score 0.06298701298701298 - nodes in this community are weakly interconnected._
- **Why does `M3Theme` connect `M3Theme` to `pyside6_qtcore`, `set_language`, `message_box.py`, `AddRoutingRuleDialog`, `Virtual Server Lists`, `UpdateDialog`, `startup_utils.py`, `message_box_types.py`, `ScreenAbout`, `screen_about.py`, `Routing Profile Management`, `Tray and Overlay Widgets`, `Color Picker`, `singbox_config.py`, `THP Subscription Processing`, `RoutingExportDialog`, `Server Row Rendering`, `._on_setting_value_changed`, `Routing Profile Controls`, `test_server_sort.py`, `Desktop Notifications`, `Routing Screen Persistence`, `Server Import Dialog`, `Experimental Power Button`, `Dashboard Traffic and Multihop`, `TaskbarView`, `Routing List Virtualization`, `.apply_theme`, `Multihop Selection`, `Routing Import Dialog`, `Traffic Speed Display`, `Ping Animation Tests`, `Profile Name Dialog`, `test_theme.py`, `ProxyProtocol`, `main_window.py`, `Shared Test Fixtures`, `read_portal_setting`, `theme.py`, `tr`, `icons.py`, `pytest`, `SegmentedPillBar`, `test_routing.py`, `QColor`, `ThemeSwatchButton`, `test_twinsock.py`, `configure_window`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `Server` (e.g. with `ResolveEngineRoutingTest` and `TestHysteria2LinkParser`) actually correct?**
  _`Server` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `start_linux_death_guard` be split into smaller, more focused modules?**
  _Cohesion score 0.09176788124156546 - nodes in this community are weakly interconnected._