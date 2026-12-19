# Graph Report - Socksicle  (2026-12-19)

## Corpus Check
- 198 files · ~194,044 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 2, .graphify-bak 1, .policy 1)

## Summary
- 4412 nodes · 11488 edges · 240 communities (125 shown, 115 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1058 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5cdf2600`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Server
- start_linux_death_guard
- lan_utils.py
- .apply_settings
- server_identity
- ping.py
- Animation and Stylesheets
- set_language
- GroupHeaderCard
- Proxy Link Parsing
- message_box.py
- XrayEngine
- Settings and Server Sorting
- proc_guard.py
- updater.py
- MessageBox
- AddRoutingRuleDialog
- RoundedWindow
- EditSubscriptionDialog
- KillSwitchManager
- Virtual Server Lists
- UpdateDialog
- test_routing.py
- main.py
- test_xray_configs.py
- BadgeWidget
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
- pytest
- Test Workflow
- Server Row Rendering
- ._on_setting_value_changed
- subscription_store.py
- Sing-box Outbound Transports
- Release Workflow
- Routing Profile Controls
- _generate_config
- twinsock.py
- .get_button_style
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
- HubRow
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
- Theme Palette Transitions
- Shared Test Fixtures
- get_portal_accent_color
- theme.py
- Connection Logs
- Desktop Features and Security
- WavyLinearProgressBar
- test_shadowsocks_parser.py
- StandardButton
- M3Theme
- Tray Menu Tests
- Circular Avatar Cache
- is_windows
- app_icon
- grant_tun_capabilities
- pytest
- test_killswitch_async_race_conditions
- ConnectionManager
- Animated Avatar
- test_routing.py
- CardActiveServer
- ExpressiveStack
- test_tun_polkit_rule_guards_ppid
- Scrollbar Overlay
- get_config_dir
- Third-party Licensing
- .apply_theme
- Connection Thread Dispatch
- Ping Reorder Motion
- .auto_import_from_clipboard
- async_ping_server_job
- Desktop Engineering Guidelines
- Dashboard Screenshot
- test_connection_manager.py
- set_autostart
- install_native_handlers
- GroupReveal
- ._toggle_locked
- test_ping.py
- ThemeSwatchButton
- test_singbox_version.py
- test_subscription_ui_and_management_flow
- Privacy and Subscriptions
- Windows OTA Updates
- _SmoothTile
- _conflict_manager
- Hardware ID Field
- About Screen Preview
- Settings Screen Preview
- test_twinsock.py
- show_lan_qr_dialog
- get_single_instance_name
- hct.py
- .toggle
- SingBoxControlAPI
- Traffic Direction Arrows
- ChevronView
- Wintun Permissions
- _lerp_color
- _qapp_available
- Connection Toggle Shortcut
- test_subscription_oversize_and_dns_errors
- _FakeProc
- cleanup_stale_engines
- ServerManager
- Settings Card Spacing
- test_vault_sealing_properties
- ElidedLabel
- _Socks5TestServer
- CleanupTest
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
- test_server_selection.py
- _QuicPingProtocol
- .add
- BottomFadeOverlay
- .show_hub
- write_config
- LegalDialog
- .__init__
- _SettingsComboBox
- message_box_types.py
- ProxyPingJob
- _RawListener
- initialize
- subscription_store.py
- test_pinned_connection_tcp_to_ip_tls_to_hostname
- _WorkerJob
- LinuxPathTest
- test_clash_traffic_monitor_handles_closed_fp_attribute_error
- MultiHopDialog
- test_expressive_desktop.py
- test_show_add_dialog_adds_server
- _finish_subscription_batch
- pause_context
- wait_for_tun_adapter_gone
- ._init_ui
- .__init__
- _stub_public_dns
- export_payload
- svg_file

## God Nodes (most connected - your core abstractions)
1. `tr()` - 291 edges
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
- `test_experiment_gate_does_not_replace_saved_window_geometry()` --calls--> `RoundedWindow`  [EXTRACTED]
  tests/test_expressive_desktop.py → ui/main_window.py
- `RoundedWindow` --uses--> `SubscriptionManager`  [INFERRED]
  ui/main_window.py → utils/subscription_manager.py
- `test_subscription_update_all_coalesces_save()` --uses--> `SubscriptionManager`  [INFERRED]
  tests/test_subscription_multinode.py → utils/subscription_manager.py
- `test_subscription_update_all_emits_updated()` --uses--> `SubscriptionManager`  [INFERRED]
  tests/test_subscription_multinode.py → utils/subscription_manager.py
- `AddRoutingRuleDialog` --uses--> `RoutingRule`  [INFERRED]
  ui/add_routing_rule_dialog.py → utils/routing_rules.py

## Import Cycles
- 2-file cycle: `utils/routing_profiles.py -> utils/routing_rules.py -> utils/routing_profiles.py`

## Communities (240 total, 115 thin omitted)

### Community 0 - "Server"
Cohesion: 0.08
Nodes (16): _qapp_available(), TestHysteria2LinkParser, TestSingBoxHysteria2Config, TestServerModelRoundTrip, test_singbox_config_includes_routing_rules(), test_server_dict_roundtrip_preserves_socks_and_http_fields(), refresh(), test_flag_detection_and_server_names() (+8 more)

### Community 1 - "start_linux_death_guard"
Cohesion: 0.13
Nodes (6): LinuxDeathGuardTest, launcher(), LinuxDeathGuard, _resolve_guard_cmd(), start_linux_death_guard(), stop_linux_death_guard()

### Community 2 - "lan_utils.py"
Cohesion: 0.15
Nodes (10): test_build_socks5_uri_and_password_generation(), test_lan_ip_discovery_filters_loopback_linklocal_and_tun(), test_lan_ip_discovery_prefers_default_route_ip(), build_socks5_uri(), generate_lan_password(), get_lan_ips(), get_primary_lan_ip(), _is_usable_lan_ipv4() (+2 more)

### Community 3 - ".apply_settings"
Cohesion: 0.14
Nodes (6): ConnectionManagerApplySettingsTest, ConnectionManagerInitTest, ConnectionManagerSwitchEngineTest, CheckLocalPortTest, test_connection_manager_applies_and_carries_over_lan_settings(), check_local_port()

### Community 4 - "server_identity"
Cohesion: 0.12
Nodes (5): test_dashboard_has_no_summary_or_ip_even_with_saved_card_options(), test_ctrl_r_refreshes_selected_subscription(), _PauseRequest, valid_multihop_pair(), server_identity()

### Community 5 - "ping.py"
Cohesion: 0.12
Nodes (14): test_async_direct_pings(), test_async_socks5_probes(), async_direct_http_ping(), async_direct_quic_ping(), async_direct_tcp_ping(), async_http_ping_via_socks5_once(), _run_probe(), async_socks5_proxy_ready() (+6 more)

### Community 6 - "Animation and Stylesheets"
Cohesion: 0.05
Nodes (15): test_shortcuts_registered_on_main_window(), fluid_easing(), motion_enabled(), spatial_easing(), is_multihop_gesture(), build_app_stylesheet(), set_role(), icon() (+7 more)

### Community 7 - "set_language"
Cohesion: 0.04
Nodes (35): _format_signature(), _restore_language(), test_i18n_catalogs_integrity(), test_live_language_switch_retranslates_open_settings_and_navigation(), test_lookup_fallbacks_and_plural_rules(), _used_tr_keys(), test_expiry_display_distinguishes_unlimited_expired_and_partial_days(), test_platform_elevation_and_killswitch_rules() (+27 more)

### Community 8 - "GroupHeaderCard"
Cohesion: 0.11
Nodes (3): GroupHeaderCard, _solid_icon(), WidgetPool

### Community 9 - "Proxy Link Parsing"
Cohesion: 0.07
Nodes (27): _b64_encode(), _b64_encode_json(), TestFromLinkBackwardCompat, TestOptimizations, TestParseHysteria2Link, TestParseTrojanLink, TestParseTuicLink, TestParseVlessLink (+19 more)

### Community 10 - "message_box.py"
Cohesion: 0.08
Nodes (23): test_apply_hyprland_window_rules(), test_configure_main_window_floating(), test_configure_main_window_tiling(), test_default_window_size_scales_for_desktop_and_compact(), test_floating_desktops(), test_get_resize_edge(), test_hyprland_reload_restores_main_window_float(), test_override_env() (+15 more)

### Community 11 - "XrayEngine"
Cohesion: 0.10
Nodes (11): EngineBinaryDiscoveryAndUsabilityTest, _magic_for_this_platform(), _make_file(), EngineIntegrationTest, _free_port(), XrayEngineClassTest, _register_all(), register_engine() (+3 more)

### Community 13 - "proc_guard.py"
Cohesion: 0.16
Nodes (11): _is_zombie(), _kernel32(), _kill_process(), process_alive(), process_executable_path(), process_start_time(), _win_close_handle(), _win_last_error() (+3 more)

### Community 14 - "updater.py"
Cohesion: 0.10
Nodes (25): test_validate_github_url_allowlist(), build_bundle(), main(), exact_version(), module_files(), parse_manifest(), runtime_id(), safe_child() (+17 more)

### Community 16 - "AddRoutingRuleDialog"
Cohesion: 0.08
Nodes (7): test_add_routing_rule_dialog(), test_add_routing_rule_dialog_action_bar(), test_segmented_pill_bar(), test_segmented_pill_bar_rapid_clicks(), AddRoutingRuleDialog, _create_input(), SegmentedPillBar

### Community 17 - "RoundedWindow"
Cohesion: 0.06
Nodes (5): test_sub_update_failed_modal_suppression(), test_ctrl_r_suppressed_when_focus_in_line_edit(), test_main_window_server_sort_and_ping_finished(), test_window_show_and_activate(), RoundedWindow

### Community 19 - "KillSwitchManager"
Cohesion: 0.11
Nodes (11): _NetshResult, test_clean_stale_linux_without_root_warns(), test_clean_stale_windows_without_admin(), test_killswitch_cleanup_and_encoding_safety(), test_killswitch_linux_nftables_lifecycle_and_rollback(), test_killswitch_windows_failure_safeties(), test_killswitch_windows_lifecycle_and_multinode(), test_read_windows_policy() (+3 more)

### Community 20 - "Virtual Server Lists"
Cohesion: 0.11
Nodes (10): test_grouped_search_filters_each_group_once(), test_server_row_reuses_text_without_country_tiles(), test_shared_fonts_across_animated_radio_buttons(), test_virtualization_ping_result_updates_when_scrolled_into_view(), test_virtualization_rebinds_only_rows_entering_the_window(), track(), test_virtualization_scrolling_updates_visible_window(), test_virtualization_selection_persistence_outside_window() (+2 more)

### Community 21 - "UpdateDialog"
Cohesion: 0.09
Nodes (10): test_git_update_source_checkout(), _LegalTextEdit, _DeltaDownloadJob, _DeltaDownloadWorker, _GitUpdateJob, get_app_dir(), is_frozen(), apply_git_update() (+2 more)

### Community 22 - "test_routing.py"
Cohesion: 0.05
Nodes (21): test_favicon_cache_dir_isolation_and_getattr(), test_favicon_resolver_offline(), test_favicon_resolver_privacy_rules(), test_favicon_resolver_thread_safety_signals(), test_favicon_safe_filename_windows_chars(), test_favicon_worker_ssrf_and_limits(), test_render_squircle_pixmap(), test_squircle_icon_widget() (+13 more)

### Community 23 - "main.py"
Cohesion: 0.06
Nodes (18): _apply_platform_style(), main(), parse_args(), run_base_test(), _show_update_result(), CLIMinimizedTest, ExitCodeTest, NoConsoleStreamTest (+10 more)

### Community 24 - "test_xray_configs.py"
Cohesion: 0.10
Nodes (13): _FakeServer, _qapp_available(), XrayDnsAndProtocolTest, XrayFullConfigTest, XraySSAndTrojanConfigTest, XrayStreamSettingsTest, XrayVlessConfigTest, XrayVmessConfigTest (+5 more)

### Community 26 - "ScreenAbout"
Cohesion: 0.07
Nodes (14): _release_response(), test_about_button_checks_selected_channel(), test_app_version_does_not_probe_cwd(), test_screen_about_full_flow(), test_update_dialog_falls_back_to_official_installer_on_verification_error(), test_update_dialog_prepares_helper_then_uses_normal_shutdown(), test_update_dialog_renders_markdown_and_screen_about_integration(), _make_line_pixmap() (+6 more)

### Community 27 - "screen_about.py"
Cohesion: 0.06
Nodes (16): test_get_log_dir_is_inside_config_dir_on_linux(), test_system_info_and_device_name_retrieval(), load_legal_text(), apply_m3_scrollbar(), get_m3_scrollbar_stylesheet(), Contributor, get_real_core_engine(), get_real_hwid() (+8 more)

### Community 28 - "Routing Profile Management"
Cohesion: 0.10
Nodes (22): test_delete_routing_profile(), test_export_and_import_all_profiles_bundle(), test_export_and_import_single_profile(), test_migration_empty_settings(), test_migration_legacy_flat_config_to_default_profile(), test_switch_routing_profile(), clone_routing_profile(), create_routing_profile() (+14 more)

### Community 30 - ".start"
Cohesion: 0.07
Nodes (14): test_singbox_engine_get_clash_api_info(), PdeathsigAndProcessLifecycleTest, ProxyEngineBaseTest, SecureConfigFileTest, SingBoxEngineTunCapabilitiesTest, test_linux_engine_starts_chain_with_both_nodes(), ConnectionFlowTest, _completed() (+6 more)

### Community 32 - "Color Picker"
Cohesion: 0.07
Nodes (4): ColorPickerDialogTest, ColorPickerDialog, _HueBar, _SVPlane

### Community 33 - "singbox_config.py"
Cohesion: 0.07
Nodes (23): _chain_config(), pair(), test_config_has_no_direct_or_single_hop_route(), test_ip_entry_needs_no_direct_dns(), test_linux_tun_chain_uses_native_redirect_without_bypass(), test_unsupported_expired_or_same_endpoint_fails_before_build(), test_wake_reconnect_keeps_both_roles(), SingBoxDnsServerTest (+15 more)

### Community 34 - "THP Subscription Processing"
Cohesion: 0.08
Nodes (12): test_thp_async_probe_and_queue(), test_thp_dns_cache_and_single_flight(), test_thp_dns_timeout_does_not_poison_cache(), test_thp_probe_sync_scenarios(), test_thp_sort_key_order(), fake_probe(), parse_target_endpoint(), ProbeQuality (+4 more)

### Community 35 - "test_smart_search.py"
Cohesion: 0.05
Nodes (40): FakeSocket, _response(), test_parser_reads_valid_responses(), test_parser_rejects_errors_and_malformed_input(), test_parser_sets_socket_timeout(), test_parser_trims_body_to_content_length(), _make_server(), test_sort_servers_by_alphabet() (+32 more)

### Community 36 - "RoutingExportDialog"
Cohesion: 0.12
Nodes (4): test_routing_export_dialog_save_and_copy(), get_file_dialog_style(), prepare_file_dialog_theme(), RoutingExportDialog

### Community 37 - "pytest"
Cohesion: 0.04
Nodes (33): EngineRegistryAndLookupTest, _qapp_available(), ResolveEngineRoutingTest, fake_check(), EngineMetadataAndTargetTest, EngineTypeTest, _qapp_available(), _qapp_available() (+25 more)

### Community 38 - "Test Workflow"
Cohesion: 0.06
Nodes (37): concurrency, cancel-in-progress, group, QT_QPA_PLATFORM, jobs, lint, test, permissions (+29 more)

### Community 40 - "._on_setting_value_changed"
Cohesion: 0.06
Nodes (11): main_win(), _qapp_available(), main_win(), _qapp_available(), test_header_buttons_emit(), _click_event(), test_engine_setting_selection_and_transitions(), test_header_tun_badge_lifecycle_and_sync() (+3 more)

### Community 41 - "subscription_store.py"
Cohesion: 0.08
Nodes (16): test_subscription_metadata_and_description(), _mock_resp(), test_http_consent_still_blocks_nonpublic_hosts(), test_refuse_logs_host_not_token(), test_http_client_exceptions_handled_gracefully(), test_multinode_same_host_and_format_parsing(), format_subscription_error(), _safe_url_host() (+8 more)

### Community 42 - "Sing-box Outbound Transports"
Cohesion: 0.08
Nodes (24): _qapp_available(), SingBoxTransportTest, SingBoxTrojanConfigTest, SingBoxTuicConfigTest, SingBoxVlessConfigTest, SingBoxVmessConfigTest, _build_singbox_anytls_outbound(), _build_singbox_http_outbound() (+16 more)

### Community 43 - "Release Workflow"
Cohesion: 0.07
Nodes (31): name, runs-on, steps, name, runs-on, steps, jobs, build-linux (+23 more)

### Community 44 - "Routing Profile Controls"
Cohesion: 0.11
Nodes (13): _qapp_available(), test_routing_profile_bar_export_actions(), test_routing_profile_bar_import_action_invalid_json(), test_routing_profile_bar_import_action_success(), test_routing_profile_bar_initialization(), test_routing_profile_bar_new_profile_action(), test_format_routing_error(), test_list_and_get_active_profiles() (+5 more)

### Community 45 - "_generate_config"
Cohesion: 0.11
Nodes (7): _FakeServer, SingBoxPortsConfigTest, SingBoxSelectorActiveServerTest, SingBoxSSConfigTest, SingBoxTunConfigTest, SingBoxTunnelOptionsTest, _generate_config()

### Community 46 - "twinsock.py"
Cohesion: 0.15
Nodes (11): test_share_token_roundtrips_and_bundles(), _b64url(), _b64url_decode(), decrypt_share(), decrypt_share_payload(), _derive_key_v3(), encrypt_share(), _extract_share_payload_bytes() (+3 more)

### Community 48 - "Desktop Notifications"
Cohesion: 0.30
Nodes (4): test_notification_manager_all_types_enabled(), test_notification_manager_individual_toggles(), test_notification_manager_master_disabled(), NotificationManager

### Community 49 - "VLESS Links"
Cohesion: 0.14
Nodes (15): test_generate_singbox_vless_outbounds(), test_generate_xray_vless_outbounds(), test_parse_vless_variants_and_invalid_inputs(), test_round_trip_export_and_parse(), test_to_server_and_from_server_bridge(), _default_alpn(), effective_sni(), export_vless_url() (+7 more)

### Community 51 - "test_single_instance.py"
Cohesion: 0.14
Nodes (7): test_notify_nonexistent_server_fails_cleanly(), test_server_and_client_notification(), test_setup_single_instance_server_registers_about_to_quit(), test_setup_single_instance_server_without_qapp(), notify_running_instance(), setup_single_instance_server(), SingleInstanceServer

### Community 52 - "Routing Screen Persistence"
Cohesion: 0.13
Nodes (5): test_routing_screen_view_with_profile_bar_integration(), test_routing_screen_empty_state_and_theme(), test_routing_screen_rule_deletion_isolated(), RoutingScreenView, RoutingSectionHeader

### Community 53 - "Clash Traffic Monitoring"
Cohesion: 0.11
Nodes (4): test_clash_traffic_monitor_handles_timeout_then_data(), test_clash_traffic_monitor_streams_and_stops(), on_traffic(), ClashTrafficMonitor

### Community 54 - "Floating Action Buttons"
Cohesion: 0.09
Nodes (4): FloatingAddButton, FloatingButton, FloatingSearchButton, _mix()

### Community 56 - "SlideContainer"
Cohesion: 0.10
Nodes (4): test_slide_container_sizing_and_transitions(), SlideContainer, _on_done(), SlideDeck

### Community 58 - "test_subscription_fetch.py"
Cohesion: 0.13
Nodes (11): _sized_resp(), test_http_import_requires_one_time_consent(), respond(), test_http_redirect_blocked_after_consent(), test_redirect_cross_origin_strips_xhwid(), test_redirect_hop_count_capped(), test_redirect_same_origin_preserves_xhwid(), test_redirect_to_private_blocked() (+3 more)

### Community 59 - "Native Startup Events"
Cohesion: 0.12
Nodes (6): _make_msg(), __new__(), test_tray_and_power_native_filters(), LinuxDBusPowerNetworkFilter, _subscribe_dbus_signal(), TrayAndPowerFilter

### Community 60 - "Animated Radio Buttons"
Cohesion: 0.11
Nodes (3): AnimatedRadioButton, _get_shared_fonts(), role_colors()

### Community 61 - "Dashboard Traffic and Multihop"
Cohesion: 0.20
Nodes (3): test_screen_main_traffic_widget_setting_toggle(), test_conditional_badge_tracks_status_without_empty_space(), ScreenMain

### Community 62 - "TaskbarView"
Cohesion: 0.15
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
Cohesion: 0.14
Nodes (3): PingReorder, _Row, row_identity()

### Community 69 - "Animated Copy Button"
Cohesion: 0.07
Nodes (3): _AccentCard, _lerp_color(), _MorphCopyButton

### Community 70 - "subscription_fetch.py"
Cohesion: 0.09
Nodes (16): test_is_cross_origin(), test_read_limited_body_chunked(), test_resolve_public_ip_literal_and_private(), _BlockedSubscription, _create_ssl_context(), _effective_port(), _is_cross_origin(), open_safe_request() (+8 more)

### Community 72 - "Multihop Selection"
Cohesion: 0.24
Nodes (14): item_by_key(), node(), test_alt_click_selects_and_clears_without_touching_live_connection(), test_alt_on_ping_animation_surface_does_not_dispatch_ordinary_click(), test_alt_x_clears_prepared_pair(), test_configure_shortcut_is_gone_and_status_badge_is_not_an_action(), test_connect_rechecks_both_hops_for_xray_bridge(), test_draft_dialog_does_not_offer_live_connection_swap() (+6 more)

### Community 74 - "Traffic Speed Display"
Cohesion: 0.19
Nodes (6): _app(), test_format_speed_units(), test_screen_main_traffic_widget_visibility_and_position(), test_traffic_speed_widget_updates_and_resets(), TrafficSpeedWidget, format_speed()

### Community 76 - "Tray Pause Tests"
Cohesion: 0.16
Nodes (3): test_kill_switch_blocks_pause_and_never_touches_rules(), test_tray_pause_uses_exact_active_server_even_if_other_row_selected(), test_unavailable_target_cancels_pause_without_changing_servers()

### Community 79 - "Ping Animation Tests"
Cohesion: 0.16
Nodes (5): _FakeBatchJob, _srv(), test_panel_ping_all_flow_and_hidden_row(), __init__(), test_ping_result_matches_by_identity_across_rebind()

### Community 81 - "Windows Job Objects"
Cohesion: 0.18
Nodes (7): WinJobTest, assign_process_to_job(), get_engine_job_object(), _get_kernel32(), _IO_COUNTERS, _JOBOBJECT_BASIC_LIMIT_INFORMATION, _JOBOBJECT_EXTENDED_LIMIT_INFORMATION

### Community 82 - "SubscriptionManager"
Cohesion: 0.13
Nodes (5): test_subscription_update_remote_title_and_custom_overrides(), test_subscription_fetch_and_manager_errors(), SubscriptionManager, _save_after(), save_subscriptions()

### Community 83 - "test_theme.py"
Cohesion: 0.13
Nodes (14): test_amoled_palette_is_pure_monochrome(), test_custom_seed_resolution(), test_dislike_analyzer(), test_dominant_color_extraction(), test_hct_blue_seed_keeps_its_hue_in_palette(), test_hct_matches_material_reference(), test_hct_to_rgb_gamut_and_round_trip(), test_matugen_import_harmonization_and_status_tokens() (+6 more)

### Community 84 - "ProxyProtocol"
Cohesion: 0.16
Nodes (11): test_singbox_tun_custom_dns(), test_xray_custom_dns(), test_xray_rejects_dot_dns(), _sample_server(), test_singbox_and_xray_reject_invalid_lan_config(), test_singbox_lan_inbound_disabled_noauth_and_auth(), test_xray_lan_inbound_noauth_and_auth(), sample_servers() (+3 more)

### Community 89 - "Theme Palette Transitions"
Cohesion: 0.14
Nodes (4): apply_theme_tokens(), theme_tokens(), ThemeSnapshotFade, clear_cache()

### Community 90 - "Shared Test Fixtures"
Cohesion: 0.14
Nodes (8): _disable_sub_auto_update(), _drain_qt_threadpool(), _forbid_privileged_commands(), guarded(), _isolate_app_config_dir(), main_win(), _mock_system_tray_and_elevation(), qapp()

### Community 91 - "get_portal_accent_color"
Cohesion: 0.11
Nodes (7): M3ThemeTest, XDGPortalThemeTest, get_portal_accent_color(), get_portal_color_scheme(), _parse_portal_accent_color(), read_portal_setting(), _unwrap_dbus_variant()

### Community 92 - "theme.py"
Cohesion: 0.15
Nodes (10): _exit_palette(), _hct(), _harmonize_hue(), tone(), _palette_tone(), _piecewise_value(), _rgb_to_lch(), _rotated_hue() (+2 more)

### Community 94 - "Desktop Features and Security"
Cohesion: 0.19
Nodes (13): MPL-2.0, Local profile data, LAN Proxy Gateway, Local SOCKS5 and HTTP proxy, Material 3, Routing profiles, Socksicle на русском, Socksicle Desktop (+5 more)

### Community 95 - "WavyLinearProgressBar"
Cohesion: 0.18
Nodes (3): test_subscription_ui_and_management_flow(), WavyLinearProgressBar, proto_key()

### Community 96 - "test_shadowsocks_parser.py"
Cohesion: 0.11
Nodes (20): _b64_encode(), _make_aead2022_link(), _make_legacy_link(), _make_sip002_link(), test_server_model_formats_and_serialization(), test_sip008_json_parsing_and_security(), test_ss_parser_plugins_and_decoding(), test_anytls_link_parsing_roundtrip_and_singbox_outbound() (+12 more)

### Community 97 - "StandardButton"
Cohesion: 0.16
Nodes (3): apply_button_style(), ButtonRole, StandardButton

### Community 98 - "M3Theme"
Cohesion: 0.09
Nodes (19): test_settings_screen_lan_section_and_qr_dialog(), test_settings_screen_notifications_hub_and_navigation(), test_settings_screen_notifications_toggles_and_live_values(), test_routing_screen_dynamic_live_height_updates(), test_settings_screen_routing_section(), _qapp_available(), test_appearance_scale_control_persists_value(), test_appearance_section_theme_spec_and_swatches() (+11 more)

### Community 99 - "Tray Menu Tests"
Cohesion: 0.13
Nodes (7): _menu_texts(), _walk(), _qapp_available(), test_collapse_toggle_does_not_rebuild_tray_menu(), test_subscription_update_rebuilds_tray_menu(), test_tray_connect_to_unknown_server_is_noop(), test_tray_disconnect_action_requests_disconnect()

### Community 100 - "Circular Avatar Cache"
Cohesion: 0.10
Nodes (4): _AvatarFetchJob, CircularAvatarView, _UpdateCheckJob, get_socksicle_user_agent()

### Community 101 - "is_windows"
Cohesion: 0.11
Nodes (9): test_killswitch_basics_and_admin_check(), test_platform_admin_and_elevation(), _resolve_ip(), _resolve_ips(), _cleanup_for_restart(), elevate_restart(), is_admin(), is_linux() (+1 more)

### Community 103 - "grant_tun_capabilities"
Cohesion: 0.11
Nodes (17): test_check_tun_capabilities(), test_files_match(), test_grant_tun_capabilities_and_polkit(), test_grant_tun_capabilities_copies_from_read_only_appimage(), test_grant_tun_capabilities_syncs_from_appdir_when_passed_config_path(), test_grant_tun_capabilities_updates_when_sha256_differs_same_size(), test_grant_tun_capabilities_windows_missing_statvfs(), test_systemd_resolved_and_rule_sync_marker() (+9 more)

### Community 104 - "pytest"
Cohesion: 0.11
Nodes (30): _fake_runtime(), _make_fake_resp(), _synthetic_release(), test_bad_manifest_or_file_does_not_leave_staging(), test_confirmed_byte_ranges_are_bounded_and_reassembled(), opened(), test_download_and_stage_delta_rejects_bad_archive_sha256(), test_download_and_stage_delta_stages_verified_files_without_installing() (+22 more)

### Community 106 - "ConnectionManager"
Cohesion: 0.17
Nodes (4): ConnectionManagerPingTest, ConnectionManagerProbeTest, test_connection_manager_hot_switch_without_disconnect(), ConnectionManager

### Community 108 - "test_routing.py"
Cohesion: 0.08
Nodes (33): test_create_and_clone_routing_profile(), test_get_profile_rules(), test_save_and_load_routing_rules_active_profile_sync(), _qapp_available(), test_build_singbox_rules(), test_build_xray_rules(), test_clean_rule_value(), test_clean_rule_value_query_and_fragment() (+25 more)

### Community 113 - "get_config_dir"
Cohesion: 0.05
Nodes (24): _make_getcap_output(), fake_run(), TestBuildConfig, TestCapabilities, TestPreMatchRules, _binary_name(), _check_usable(), _find_binary() (+16 more)

### Community 114 - "Third-party Licensing"
Cohesion: 0.22
Nodes (10): GPL-3.0, Material Design Symbols, MIT License, PySide6 and Qt 6, Third-party licenses, Лицензии стороннего ПО, Acceptable use, Terms of service (+2 more)

### Community 115 - ".apply_theme"
Cohesion: 0.13
Nodes (5): _coerce_seed(), _detect_linux_wallpaper_path(), get_linux_wallpaper_accent_color(), _get_preferred_scheme_type(), _normalize_matugen_scheme_type()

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
Cohesion: 0.13
Nodes (10): test_async_hysteria2_falls_back_to_tcp_when_quic_fails(), _run(), test_async_ping_all_checks_proxy_ready_once_per_batch(), test_async_ping_all_direct_by_default_ignores_socks5(), test_async_ping_jobs_and_batch(), test_async_ping_server_job_bounded_by_eff_timeout(), async_ping_all(), _ping_one() (+2 more)

### Community 120 - "Desktop Engineering Guidelines"
Cohesion: 0.25
Nodes (6): Desktop engineering rules, Graphify code navigation, Proxy DNS routing, Contributing, Offscreen Qt tests, HTTPS subscriptions

### Community 121 - "Dashboard Screenshot"
Cohesion: 0.22
Nodes (9): Search magnifier, Speedometer dial, World map globe, Speed gauge, Home tab, Disconnected proxy and TUN switch, Server protocol and latency, Socksicle server list (+1 more)

### Community 122 - "test_connection_manager.py"
Cohesion: 0.15
Nodes (6): ConnectionManagerDisconnectTest, ConnectionManagerToggleSerializationTest, _qapp_available(), test_async_probe_job_delivers_result_via_signal(), test_chain_readiness_checks_end_to_end(), _AsyncProbeJob

### Community 123 - "set_autostart"
Cohesion: 0.24
Nodes (5): test_autostart_lifecycle_cross_platform(), find_usable_backend(), get_autostart_desktop_path(), is_autostart_enabled(), set_autostart()

### Community 124 - "install_native_handlers"
Cohesion: 0.11
Nodes (7): test_excepthook_and_sigint_handlers(), test_platform_env_and_handlers(), desktop_file_name(), install_excepthook(), install_native_handlers(), _register_taskbar_created_message(), setup_sigint_handler()

### Community 128 - "test_ping.py"
Cohesion: 0.10
Nodes (15): _auto_cleanup_ping_servers(), _Socks5RateLimitedServer, test_http_ping_handles_429_rate_limit(), test_http_probe_status_line_validation(), test_parse_ping_url_rejects_invalid_input(), test_parse_ping_url_variants(), test_ping_http_responses_and_failures(), test_ping_methods_and_dispatch() (+7 more)

### Community 130 - "test_singbox_version.py"
Cohesion: 0.14
Nodes (10): test_get_singbox_version_no_binary(), test_get_singbox_version_parses_stdout(), test_get_singbox_version_unknown_on_failure(), test_is_singbox_version_supported(), test_parse_singbox_version_invalid(), test_parse_singbox_version_supported_formats(), _find_binary(), get_singbox_version() (+2 more)

### Community 132 - "Privacy and Subscriptions"
Cohesion: 0.29
Nodes (7): External subscription updates, Local installation ID, Network traffic no-logs policy, Privacy policy, Voluntary diagnostic sharing, Политика конфиденциальности, Independent subscription providers

### Community 133 - "Windows OTA Updates"
Cohesion: 0.29
Nodes (4): Update rollback, utils.ota_bundle, Windows modular OTA, GitHub Releases

### Community 135 - "_conflict_manager"
Cohesion: 0.29
Nodes (3): _conflict_manager(), _StubEngine, test_tun_conflict_retry_lifecycle()

### Community 137 - "About Screen Preview"
Cohesion: 0.33
Nodes (6): About information tab, Device and core versions, Socksicle About screen, Support logs, TwinSock key for tws3 links, Purple Socksicle emblem

### Community 138 - "Settings Screen Preview"
Cohesion: 0.33
Nodes (6): Settings gear tab, Appearance and notifications, Connection and routing, Ping and subscription settings, Socksicle settings screen, Tunnel and LAN proxy

### Community 139 - "test_twinsock.py"
Cohesion: 0.18
Nodes (7): _ss_link(), test_add_server_dialog_hints_tws3(), test_export_import_and_file_safety(), test_share_token_edge_cases_and_tampering(), test_subscription_and_secret_fields_sealing(), vault_env(), import_payload()

### Community 140 - "show_lan_qr_dialog"
Cohesion: 0.17
Nodes (7): _build_qr_overlay_dialog(), mousePressEvent(), paintEvent(), _qr_image(), show_lan_qr_dialog(), _copy_uri(), show_server_qr_dialog()

### Community 141 - "get_single_instance_name"
Cohesion: 0.22
Nodes (3): SingleInstanceLockTest, acquire_single_instance_lock(), get_single_instance_name()

### Community 142 - "hct.py"
Cohesion: 0.24
Nodes (11): lerp_color_hex(), lerp_theme_tokens(), _default_viewing_conditions(), _delinearize(), hct_to_rgb(), _linearize(), _matmul(), _ViewingConditions (+3 more)

### Community 143 - ".toggle"
Cohesion: 0.17
Nodes (5): test_connect_disconnect_updates_the_ui(), ConnectionManagerToggleTest, test_tun_retry_does_not_restore_spent_retry_budget(), test_failed_chain_start_cannot_retry_exit_on_its_own(), test_manager_retry_reuses_both_nodes_and_never_downgrades()

### Community 147 - "Wintun Permissions"
Cohesion: 0.40
Nodes (5): Wintun License, TUN permissions, Linux Polkit authorization, System-wide TUN, Wintun

### Community 151 - "test_subscription_oversize_and_dns_errors"
Cohesion: 0.15
Nodes (4): _refusing_open(), mock_open(), test_subscription_oversize_and_dns_errors(), test_subscription_ssrf_and_ip_validation()

### Community 153 - "cleanup_stale_engines"
Cohesion: 0.24
Nodes (8): MarkerTest, cleanup_stale_engines(), marker_path(), _paths_match(), read_pid_marker(), remove_pid_marker(), _state_dir(), write_pid_marker()

### Community 154 - "ServerManager"
Cohesion: 0.25
Nodes (5): test_save_manual_servers_atomic(), test_save_manual_servers_failure_preserves_original(), test_save_settings_is_atomic_and_handles_oserror(), test_share_key_generation_and_persistence(), ServerManager

### Community 156 - "test_vault_sealing_properties"
Cohesion: 0.23
Nodes (11): test_vault_sealing_properties(), test_vault_tamper_and_legacy_handling(), _seal_subscription(), decrypt_field(), detokenize(), encrypt_field(), seal_dict(), _strip_token_prefix() (+3 more)

### Community 158 - "_Socks5TestServer"
Cohesion: 0.18
Nodes (4): _Socks5TestServer, test_async_batch_ping_job_execution_and_options(), test_async_ping_server_job_silent_socks_bounded_by_single_timeout(), AsyncBatchPingJob

### Community 159 - "CleanupTest"
Cohesion: 0.18
Nodes (4): CleanupTest, importlib_rmtree(), ProcessLivenessPlatformTest, _sleep_proc()

### Community 207 - ".test_port_availability_and_selection"
Cohesion: 0.18
Nodes (4): FreePortTest, pick_free_port(), port_available(), wait_for_port_available()

### Community 209 - "test_server_selection.py"
Cohesion: 0.20
Nodes (9): _flat_names(), _link(), test_expired_selection_keeps_connected_server(), test_hotswap_xhttp_shows_info_dialog(), test_selection_subscription_update_and_fallback(), test_selection_survives_group_collapse_and_connect(), test_server_identity_rules(), test_server_row_deletion_semantics() (+1 more)

### Community 211 - ".add"
Cohesion: 0.17
Nodes (4): test_subscription_import_drops_insecure_flag(), test_subscription_pinned_cert_does_not_disable_singbox_tls(), test_subscription_manager_sends_stable_installation_hwid(), _drop_untrusted_insecure()

### Community 214 - "write_config"
Cohesion: 0.24
Nodes (3): TestDaemon, TestWriteConfig, write_config()

### Community 219 - "message_box_types.py"
Cohesion: 0.22
Nodes (3): get_card_stylesheet(), get_icon_style(), resolve_theme()

### Community 220 - "ProxyPingJob"
Cohesion: 0.28
Nodes (3): test_disconnect_cancels_inflight_geo_and_ping_token(), test_proxy_ping_job(), ProxyPingJob

### Community 221 - "_RawListener"
Cohesion: 0.25
Nodes (3): _RawListener, test_async_direct_http_ping_headers_and_failure(), _run()

### Community 222 - "initialize"
Cohesion: 0.22
Nodes (4): StaleKillSwitchWarningTest, configure_pixmap_cache(), initialize(), set_app_user_model_id()

### Community 223 - "subscription_store.py"
Cohesion: 0.05
Nodes (13): motion_on(), test_real_classic_page_and_group_transitions(), _make_window(), _qapp_available(), test_main_window_reentry_guards(), _capture_req_urlopen(), _header(), test_installation_id_and_hwid_headers() (+5 more)

### Community 228 - "MultiHopDialog"
Cohesion: 0.60
Nodes (3): test_keyboard_dialog_can_apply_prefilled_pair_without_connecting(), test_dialog_requires_distinct_hops_and_preserves_choice(), MultiHopDialog

### Community 231 - "_finish_subscription_batch"
Cohesion: 0.40
Nodes (3): _finish_subscription_batch(), test_subscription_update_all_coalesces_save(), test_subscription_update_all_emits_updated()

### Community 233 - "wait_for_tun_adapter_gone"
Cohesion: 0.40
Nodes (3): test_wait_for_tun_adapter_gone_scenarios(), tun_adapter_present(), wait_for_tun_adapter_gone()

## Knowledge Gaps
- **83 isolated node(s):** `socksicle`, `Material Design Symbols`, `MIT License`, `PySide6 and Qt 6`, `Acceptable use` (+78 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1535 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **115 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tr()` connect `set_language` to `Server`, `lan_utils.py`, `server_identity`, `Animation and Stylesheets`, `GroupHeaderCard`, `Proxy Link Parsing`, `message_box.py`, `XrayEngine`, `Settings and Server Sorting`, `AddRoutingRuleDialog`, `RoundedWindow`, `EditSubscriptionDialog`, `KillSwitchManager`, `Virtual Server Lists`, `UpdateDialog`, `test_routing.py`, `main.py`, `ScreenAbout`, `screen_about.py`, `Routing Profile Management`, `Proxy Engine Lifecycle`, `.start`, `Tray and Overlay Widgets`, `Color Picker`, `singbox_config.py`, `RoutingExportDialog`, `pytest`, `Server Row Rendering`, `._on_setting_value_changed`, `subscription_store.py`, `Routing Profile Controls`, `_generate_config`, `Desktop Notifications`, `Floating Taskbar`, `Routing Screen Persistence`, `Floating Action Buttons`, `Server Import Dialog`, `test_subscription_fetch.py`, `Animated Radio Buttons`, `Dashboard Traffic and Multihop`, `TaskbarView`, `subscription_fetch.py`, `HubRow`, `Multihop Selection`, `Routing Import Dialog`, `TunToggleBar`, `SubscriptionManager`, `ProxyProtocol`, `Telemetry Card`, `Material Scroll Area`, `Server Filter Tabs`, `test_shadowsocks_parser.py`, `StandardButton`, `M3Theme`, `is_windows`, `ConnectionManager`, `test_routing.py`, `CardActiveServer`, `._toggle_locked`, `ThemeSwatchButton`, `test_subscription_ui_and_management_flow`, `test_twinsock.py`, `show_lan_qr_dialog`, `.toggle`, `ChevronView`, `_StartOkEngine`, `.show_hub`, `message_box_types.py`, `subscription_store.py`, `_WorkerJob`, `MultiHopDialog`, `._init_ui`?**
  _High betweenness centrality (0.234) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `M3Theme` (e.g. with `ColorPickerDialogTest` and `M3ThemeTest`) actually correct?**
  _`M3Theme` has 12 INFERRED edges - model-reasoned connections that need verification._
- **What connects `socksicle`, `Material Design Symbols`, `MIT License` to the rest of the system?**
  _83 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Server` be split into smaller, more focused modules?**
  _Cohesion score 0.07678075855689177 - nodes in this community are weakly interconnected._
- **Why does `M3Theme` connect `M3Theme` to `Animation and Stylesheets`, `set_language`, `message_box.py`, `Settings and Server Sorting`, `AddRoutingRuleDialog`, `Virtual Server Lists`, `main.py`, `ScreenAbout`, `screen_about.py`, `Routing Profile Management`, `Tray and Overlay Widgets`, `Color Picker`, `singbox_config.py`, `THP Subscription Processing`, `test_smart_search.py`, `RoutingExportDialog`, `pytest`, `Server Row Rendering`, `._on_setting_value_changed`, `Routing Profile Controls`, `.get_button_style`, `Routing Screen Persistence`, `Server Import Dialog`, `Experimental Power Button`, `Dashboard Traffic and Multihop`, `TaskbarView`, `Routing List Virtualization`, `Multihop Selection`, `Routing Import Dialog`, `Traffic Speed Display`, `Ping Animation Tests`, `Profile Name Dialog`, `test_theme.py`, `Shared Test Fixtures`, `get_portal_accent_color`, `theme.py`, `WavyLinearProgressBar`, `app_icon`, `pytest`, `test_routing.py`, `.apply_theme`, `ThemeSwatchButton`, `test_twinsock.py`, `hct.py`, `message_box_types.py`, `subscription_store.py`, `MultiHopDialog`, `test_expressive_desktop.py`, `.__init__`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `Server` (e.g. with `ResolveEngineRoutingTest` and `TestHysteria2LinkParser`) actually correct?**
  _`Server` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `start_linux_death_guard` be split into smaller, more focused modules?**
  _Cohesion score 0.13 - nodes in this community are weakly interconnected._