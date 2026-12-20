# Graph Report - Socksicle  (2026-12-20)

## Corpus Check
- 243 files · ~226,094 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 2, .policy 1, .rules 1)

## Summary
- 5120 nodes · 13914 edges · 243 communities (136 shown, 107 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1248 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4ffa3e0b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- kill_switch.cpp
- start_linux_death_guard
- test_lan_proxy.py
- test_connection_manager.py
- routing_profile_bar.py
- thp.py
- pyside6_qtcore
- tr
- server_list_panel.py
- Proxy Link Parsing
- main_window.py
- CleanupTest
- Settings and Server Sorting
- proc_guard.py
- updater.py
- MessageBox
- AddRoutingRuleDialog
- RoundedWindow
- EditSubscriptionDialog
- KillSwitchManager
- killswitch_windows.py
- UpdateDialog
- icon_resolver.py
- main.py
- XrayEngine
- killswitch_linux.py
- screen_about.py
- LegalDialog
- test_killswitch_connection_v2.py
- Proxy Engine Lifecycle
- SingBoxEngine
- Tray and Overlay Widgets
- Color Picker
- singbox_config.py
- THP Subscription Processing
- test_smart_search.py
- test_updater.py
- json
- Test Workflow
- Server Row Rendering
- BottomFadeOverlay
- test_routing.py
- singbox_outbounds.py
- Release Workflow
- .toggle_connection
- _FakeServer
- twinsock.py
- ._setup_ui
- NotificationManager
- VLESS Links
- Floating Taskbar
- test_single_instance.py
- test_routing_profile_bar.py
- Clash Traffic Monitoring
- Floating Action Buttons
- Server Import Dialog
- SlideContainer
- Experimental Power Button
- startup_utils.py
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
- _PinnedHTTPSConnection
- _SettingsComboBox
- Multihop Selection
- Routing Import Dialog
- hashlib
- Toggle Switch Motion
- SlideDeck
- Virtual Server Groups
- TunToggleBar
- Ping Animation Tests
- Profile Name Dialog
- Windows Job Objects
- SubscriptionManager
- awg_linux_runtime.py
- Server
- Telemetry Card
- Material Scroll Area
- run_app
- Server Filter Tabs
- theme.py
- Shared Test Fixtures
- test_screen_settings.py
- ServerListPanel
- Connection Logs
- Desktop Features and Security
- message_box.py
- subscription_store.py
- grant_tun_capabilities
- ConnectionManager
- Tray Menu Tests
- awg_http_app_netns.py
- test_killswitch.py
- test_tray_pause.py
- platform_utils.py
- OptionCard
- awg_windows.py
- test_singbox_version.py
- ._handle_process_stopped
- RoutingExportDialog
- ElidedLabel
- ExpressiveStack
- .apply_theme
- RoutingRuleRow
- WavyLinearProgressBar
- Third-party Licensing
- QColor
- test_clash_traffic.py
- find_overlay_target
- .auto_import_from_clipboard
- async_ping_server_job
- Desktop Engineering Guidelines
- Dashboard Screenshot
- get_engine
- server_identity
- awg_profile.py
- GroupReveal
- RoutingProfileBar
- parse_awg_profile
- ping.py
- ._build_appearance
- ._toggle_locked
- hct.py
- Privacy and Subscriptions
- Windows OTA Updates
- _ToggleJob
- SingBoxDaemon
- _HwidField
- About Screen Preview
- Settings Screen Preview
- test_xray_bridge_switch.py
- M3ThemeTest
- killswitch_linux_netns.py
- test_theme.py
- LinuxTunError
- SingBoxControlAPI
- check-kill-switch-lab.py
- _OverlayPill
- ._add_button_internal
- build_config
- ._on_setting_value_changed
- Connection Toggle Shortcut
- _stub_public_dns
- LinuxAwgTunnel
- _ArrowIcon
- _Socks5RateLimitedServer
- Settings Card Spacing
- AmneziaWGEngine
- .import_from_text
- AsyncBatchPingJob
- AmneziaWG Beta distribution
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
- SecureConfigFileTest
- .toggle
- AwgPackage
- test_awg_windows.py
- multihop_colors.py
- write_pid_marker
- _extract_dominant_color_from_image
- test_killswitch_config_v2.py
- Windows Kill Switch backend
- humanize_error
- get_primary_lan_ip
- TestControlAPI
- BadgeWidget
- async_direct_http_ping
- isolated_runtime
- test_notifications.py
- .test_port_availability_and_selection
- _FakeProc
- _find_binary
- SignalBarsView
- LinuxDeathGuard
- get_linux_wallpaper_accent_color
- _conflict_manager
- VirtualGroup
- run_inside
- MultiHopDialog
- Marker
- .test_engine_propagation_and_cert_hint
- WidgetPool
- SingBoxSelectorActiveServerTest
- test_read_limited_body_slowloris_timeout
- README.md

## God Nodes (most connected - your core abstractions)
1. `tr()` - 344 edges
2. `Server` - 174 edges
3. `M3Theme` - 161 edges
4. `RoundedWindow` - 146 edges
5. `ConnectionManager` - 139 edges
6. `ProxyProtocol` - 124 edges
7. `SettingsScreen` - 115 edges
8. `SingBoxEngine` - 83 edges
9. `MessageBox` - 82 edges
10. `server_identity()` - 78 edges

## Surprising Connections (you probably didn't know these)
- `run_inside()` --uses--> `BridgeSwitchResult`  [INFERRED]
  tests/integration/xray_bridge_swap_netns.py → utils/engines/xray_bridge.py
- `run_inside()` --uses--> `ProxyProtocol`  [INFERRED]
  tests/integration/xray_bridge_swap_netns.py → utils/server_model.py
- `test_registry_and_secure_manual_roundtrip()` --uses--> `EngineType`  [INFERRED]
  tests/test_awg_connection.py → utils/engines/base.py
- `test_unavailable_binary_never_starts_another_engine()` --uses--> `EngineType`  [INFERRED]
  tests/test_awg_connection.py → utils/engines/base.py
- `preflight()` --calls--> `CheckResult`  [EXTRACTED]
  tests/test_awg_connection.py → utils/engines/base.py

## Import Cycles
- 2-file cycle: `utils/routing_profiles.py -> utils/routing_rules.py -> utils/routing_profiles.py`

## Communities (243 total, 107 thin omitted)

### Community 0 - "kill_switch.cpp"
Cohesion: 0.06
Nodes (27): Address, ipv4, ipv6, v6, app(), AppId, value, Condition (+19 more)

### Community 1 - "start_linux_death_guard"
Cohesion: 0.21
Nodes (4): LinuxDeathGuardTest, launcher(), _resolve_guard_cmd(), start_linux_death_guard()

### Community 2 - "test_lan_proxy.py"
Cohesion: 0.24
Nodes (9): _sample_server(), test_lan_ip_discovery_filters_loopback_linklocal_and_tun(), test_singbox_and_xray_reject_invalid_lan_config(), test_singbox_lan_inbound_disabled_noauth_and_auth(), test_xray_lan_inbound_noauth_and_auth(), get_lan_ips(), _is_usable_lan_ipv4(), _lan_preference_key() (+1 more)

### Community 3 - "test_connection_manager.py"
Cohesion: 0.08
Nodes (13): test_killswitch_probe_verifies_off_gui_thread(), ConnectionManagerDisconnectTest, ConnectionManagerPingTest, ConnectionManagerToggleSerializationTest, _qapp_available(), test_async_probe_job_delivers_result_via_signal(), test_connection_manager_hot_switch_without_disconnect(), test_disconnect_cancels_inflight_geo_and_ping_token() (+5 more)

### Community 4 - "routing_profile_bar.py"
Cohesion: 0.09
Nodes (28): test_delete_routing_profile(), test_export_and_import_all_profiles_bundle(), test_export_and_import_single_profile(), test_list_and_get_active_profiles(), test_migration_empty_settings(), test_migration_legacy_flat_config_to_default_profile(), test_rename_routing_profile(), test_switch_routing_profile() (+20 more)

### Community 5 - "thp.py"
Cohesion: 0.15
Nodes (3): test_thp_probe_sync_scenarios(), _configure_udp_socket(), ProbeQuality

### Community 6 - "pyside6_qtcore"
Cohesion: 0.06
Nodes (12): reviewed_checkout(), test_packaged_setup_shows_modes_without_install_commands(), test_successful_linux_save_shows_and_reopens_copy_only_setup(), motion_on(), test_real_classic_page_and_group_transitions(), test_shortcuts_registered_on_main_window(), fluid_easing(), motion_enabled() (+4 more)

### Community 7 - "tr"
Cohesion: 0.04
Nodes (30): _release_response(), test_about_button_checks_selected_channel(), _format_signature(), _restore_language(), test_i18n_catalogs_integrity(), test_live_language_switch_retranslates_open_settings_and_navigation(), test_lookup_fallbacks_and_plural_rules(), _used_tr_keys() (+22 more)

### Community 8 - "server_list_panel.py"
Cohesion: 0.06
Nodes (8): GroupHeaderCard, _solid_icon(), create_or_update_group_card(), pixmap(), set_button_icon(), set_label_icon(), svg_file(), _tinted_svg()

### Community 9 - "Proxy Link Parsing"
Cohesion: 0.07
Nodes (27): _b64_encode(), _b64_encode_json(), TestFromLinkBackwardCompat, TestOptimizations, TestParseHysteria2Link, TestParseTrojanLink, TestParseTuicLink, TestParseVlessLink (+19 more)

### Community 10 - "main_window.py"
Cohesion: 0.07
Nodes (29): test_apply_hyprland_window_rules(), test_configure_main_window_floating(), test_configure_main_window_tiling(), test_default_window_size_scales_for_desktop_and_compact(), test_floating_desktops(), test_get_resize_edge(), test_hyprland_reload_restores_main_window_float(), test_override_env() (+21 more)

### Community 11 - "CleanupTest"
Cohesion: 0.18
Nodes (4): CleanupTest, importlib_rmtree(), ProcessLivenessPlatformTest, _sleep_proc()

### Community 12 - "Settings and Server Sorting"
Cohesion: 0.08
Nodes (4): test_kill_switch_does_not_inherit_removed_setting(), test_settings_screen_notifications_hub_and_navigation(), test_settings_screen_hub_layout_navigation_and_live_values(), SettingsScreen

### Community 13 - "proc_guard.py"
Cohesion: 0.12
Nodes (16): test_wait_for_tun_adapter_gone_scenarios(), cleanup_stale_engines(), _is_zombie(), _kernel32(), _kill_process(), _paths_match(), process_alive(), process_executable_path() (+8 more)

### Community 14 - "updater.py"
Cohesion: 0.08
Nodes (30): test_published_linux_asset_uses_existing_github_redirect_policy(), test_ota_rejects_native_awg_install_targets(), test_validate_github_url_allowlist(), build_bundle(), main(), exact_version(), module_files(), parse_manifest() (+22 more)

### Community 16 - "AddRoutingRuleDialog"
Cohesion: 0.08
Nodes (7): test_add_routing_rule_dialog(), test_add_routing_rule_dialog_action_bar(), test_segmented_pill_bar(), test_segmented_pill_bar_rapid_clicks(), AddRoutingRuleDialog, _create_input(), SegmentedPillBar

### Community 17 - "RoundedWindow"
Cohesion: 0.05
Nodes (11): test_dashboard_has_no_summary_or_ip_even_with_saved_card_options(), test_experiment_gate_does_not_replace_saved_window_geometry(), test_experiment_hidden_at_start_even_if_saved(), test_guarded_wake_ignores_late_completion_after_manual_cancel(), test_guarded_wake_waits_for_teardown_before_scheduling_reconnect(), test_sub_update_failed_modal_suppression(), test_ctrl_r_refreshes_selected_subscription(), test_ctrl_r_suppressed_when_focus_in_line_edit() (+3 more)

### Community 18 - "EditSubscriptionDialog"
Cohesion: 0.10
Nodes (4): EditSubscriptionDialog, _toggle_desc(), icon(), resolve_group_icon()

### Community 19 - "KillSwitchManager"
Cohesion: 0.14
Nodes (13): assert_application_crash(), node(), test_bootstrap_exception_only_during_lookup(), test_debug_launch_never_claims_another_guard(), test_failed_bootstrap_leaves_blank_deny(), test_failed_remove_keeps_recovery_journal(), test_guard_is_verified_before_allowing_proxy_or_tun(), test_legacy_journal_never_restores_global_profiles() (+5 more)

### Community 20 - "killswitch_windows.py"
Cohesion: 0.14
Nodes (14): api(), test_bad_peer_does_not_replace_current_policy(), test_bootstrap_does_not_open_tunnel(), test_bootstrap_refuses_general_purpose_python(), test_executable_cannot_be_relative(), test_interface_and_endpoint_are_passed_exactly(), test_prestart_policy_has_no_interface_or_proxy_wildcard(), test_read_back_crash_state_does_not_remove_rules() (+6 more)

### Community 21 - "UpdateDialog"
Cohesion: 0.10
Nodes (10): test_app_version_does_not_probe_cwd(), test_update_dialog_falls_back_to_official_installer_on_verification_error(), test_update_dialog_prepares_helper_then_uses_normal_shutdown(), test_update_dialog_renders_markdown_and_screen_about_integration(), _DeltaDownloadJob, _DeltaDownloadWorker, _GitUpdateJob, UpdateDialog (+2 more)

### Community 22 - "icon_resolver.py"
Cohesion: 0.07
Nodes (15): test_favicon_cache_dir_isolation_and_getattr(), test_read_limited_body_chunked(), render_squircle_pixmap(), SquircleIconWidget, _FaviconFetchWorker, get_favicon_cache_dir(), get_installed_applications(), __getattr__() (+7 more)

### Community 23 - "main.py"
Cohesion: 0.05
Nodes (21): _apply_platform_style(), main(), parse_args(), run_base_test(), _show_update_result(), CLIMinimizedTest, ExitCodeTest, LinuxPathTest (+13 more)

### Community 24 - "XrayEngine"
Cohesion: 0.07
Nodes (19): EngineIntegrationTest, _FakeServer, _qapp_available(), XrayDnsAndProtocolTest, XrayEngineClassTest, XrayFullConfigTest, XraySSAndTrojanConfigTest, XrayStreamSettingsTest (+11 more)

### Community 25 - "killswitch_linux.py"
Cohesion: 0.14
Nodes (22): _mock_nft(), test_bootstrap_permit_does_not_allow_tunnel_proxy_or_dns(), test_endpoint_scope_and_device_allowlist(), test_invalid_endpoint_is_rejected(), test_invalid_snapshot_stops_start_without_removing_protection(), test_never_touch_foreign_or_legacy_table(), test_switch_replaces_owned_table_in_one_batch_and_cleanup_is_idempotent(), apply() (+14 more)

### Community 26 - "screen_about.py"
Cohesion: 0.05
Nodes (17): test_native_is_never_an_about_cli_command_or_tcp_ping(), test_screen_about_full_flow(), test_system_info_and_device_name_retrieval(), BlobAvatarView, load_legal_text(), apply_m3_scrollbar(), get_m3_scrollbar_stylesheet(), Contributor (+9 more)

### Community 27 - "LegalDialog"
Cohesion: 0.16
Nodes (3): format_legal_html(), LegalDialog, _LegalTextEdit

### Community 28 - "test_killswitch_connection_v2.py"
Cohesion: 0.10
Nodes (13): FakeEngine, node(), protected(), test_direct_split_rule_rejected_after_arming(), test_guard_install_failure_prevents_process_start(), test_multihop_only_allows_physical_entry(), test_queued_error_from_previous_process_does_not_stop_replacement(), test_queued_stop_from_failed_connection_does_not_stop_replacement_probe() (+5 more)

### Community 30 - "SingBoxEngine"
Cohesion: 0.09
Nodes (10): test_singbox_engine_get_clash_api_info(), PdeathsigAndProcessLifecycleTest, ProxyEngineBaseTest, SingBoxEngineTunCapabilitiesTest, ConnectionFlowTest, SingBoxEngineBridgeLifecycleTest, _find_binary(), _find_free_port() (+2 more)

### Community 32 - "Color Picker"
Cohesion: 0.07
Nodes (4): ColorPickerDialogTest, ColorPickerDialog, _HueBar, _SVPlane

### Community 33 - "singbox_config.py"
Cohesion: 0.05
Nodes (38): TestPreMatchRules, _chain_config(), pair(), test_config_has_no_direct_or_single_hop_route(), test_ip_entry_needs_no_direct_dns(), test_linux_tun_chain_uses_native_redirect_without_bypass(), test_unsupported_expired_or_same_endpoint_fails_before_build(), test_wake_reconnect_keeps_both_roles() (+30 more)

### Community 34 - "THP Subscription Processing"
Cohesion: 0.09
Nodes (10): test_thp_async_probe_and_queue(), test_thp_dns_cache_and_single_flight(), test_thp_dns_timeout_does_not_poison_cache(), test_thp_sort_key_order(), fake_probe(), parse_target_endpoint(), Thp, _worker() (+2 more)

### Community 35 - "test_smart_search.py"
Cohesion: 0.05
Nodes (46): FakeSocket, _response(), test_parser_reads_valid_responses(), test_parser_rejects_errors_and_malformed_input(), test_parser_sets_socket_timeout(), test_parser_trims_body_to_content_length(), prepare(), respond() (+38 more)

### Community 36 - "test_updater.py"
Cohesion: 0.08
Nodes (33): _fake_runtime(), _make_fake_resp(), _synthetic_release(), test_bad_manifest_or_file_does_not_leave_staging(), test_confirmed_byte_ranges_are_bounded_and_reassembled(), opened(), test_download_and_stage_delta_rejects_bad_archive_sha256(), test_download_and_stage_delta_stages_verified_files_without_installing() (+25 more)

### Community 37 - "json"
Cohesion: 0.03
Nodes (61): DoH, peer(), Proxy, Tcp, Tcp6, stop(), upstream(), guard() (+53 more)

### Community 38 - "Test Workflow"
Cohesion: 0.06
Nodes (37): concurrency, cancel-in-progress, group, QT_QPA_PLATFORM, jobs, lint, test, permissions (+29 more)

### Community 39 - "Server Row Rendering"
Cohesion: 0.20
Nodes (3): test_settings_and_server_item_ping_display_modes(), test_lazy_timer_and_animation_allocation(), ServerItem

### Community 41 - "test_routing.py"
Cohesion: 0.07
Nodes (34): test_routing_profile_bar_export_actions(), test_create_and_clone_routing_profile(), test_get_profile_rules(), test_save_and_load_routing_rules_active_profile_sync(), _qapp_available(), test_build_singbox_rules(), test_build_xray_rules(), test_clean_rule_value() (+26 more)

### Community 42 - "singbox_outbounds.py"
Cohesion: 0.11
Nodes (20): SingBoxTransportTest, _build_singbox_anytls_outbound(), _build_singbox_http_outbound(), _build_singbox_hysteria2_outbound(), _build_singbox_ss_outbound(), _build_singbox_transport(), _build_singbox_trojan_outbound(), _build_singbox_tuic_outbound() (+12 more)

### Community 43 - "Release Workflow"
Cohesion: 0.07
Nodes (31): name, runs-on, steps, name, runs-on, steps, jobs, build-linux (+23 more)

### Community 45 - "_FakeServer"
Cohesion: 0.12
Nodes (5): test_linux_engine_starts_chain_with_both_nodes(), _FakeServer, SingBoxTunConfigTest, SingBoxTunnelOptionsTest, SingBoxVmessConfigTest

### Community 46 - "twinsock.py"
Cohesion: 0.06
Nodes (33): test_registry_and_secure_manual_roundtrip(), test_save_manual_servers_atomic(), test_save_manual_servers_failure_preserves_original(), _ss_link(), test_export_import_and_file_safety(), test_save_settings_is_atomic_and_handles_oserror(), test_share_key_generation_and_persistence(), test_share_token_edge_cases_and_tampering() (+25 more)

### Community 48 - "NotificationManager"
Cohesion: 0.30
Nodes (4): test_notification_manager_all_types_enabled(), test_notification_manager_individual_toggles(), test_notification_manager_master_disabled(), NotificationManager

### Community 49 - "VLESS Links"
Cohesion: 0.14
Nodes (15): test_generate_singbox_vless_outbounds(), test_generate_xray_vless_outbounds(), test_parse_vless_variants_and_invalid_inputs(), test_round_trip_export_and_parse(), test_to_server_and_from_server_bridge(), _default_alpn(), effective_sni(), export_vless_url() (+7 more)

### Community 51 - "test_single_instance.py"
Cohesion: 0.10
Nodes (10): SingleInstanceLockTest, test_notify_nonexistent_server_fails_cleanly(), test_server_and_client_notification(), test_setup_single_instance_server_registers_about_to_quit(), test_setup_single_instance_server_without_qapp(), acquire_single_instance_lock(), get_single_instance_name(), notify_running_instance() (+2 more)

### Community 52 - "test_routing_profile_bar.py"
Cohesion: 0.11
Nodes (8): _qapp_available(), test_routing_collapsed_header_and_filter_width(), test_routing_filter_measures_visible_rows(), test_routing_screen_view_with_profile_bar_integration(), test_routing_section_reverses_without_compressing_rows(), test_routing_screen_rule_deletion_isolated(), RoutingSection, RoutingScreenView

### Community 53 - "Clash Traffic Monitoring"
Cohesion: 0.09
Nodes (5): test_clash_traffic_monitor_handles_closed_fp_attribute_error(), test_clash_traffic_monitor_handles_timeout_then_data(), test_clash_traffic_monitor_streams_and_stops(), on_traffic(), ClashTrafficMonitor

### Community 54 - "Floating Action Buttons"
Cohesion: 0.09
Nodes (4): FloatingAddButton, FloatingButton, FloatingSearchButton, _mix()

### Community 55 - "Server Import Dialog"
Cohesion: 0.09
Nodes (5): test_experiments_defaults_off_and_warns(), test_picker_reads_local_conf(), test_picker_rejects_fifo_before_open(), test_add_server_dialog_hints_tws3(), AddServerDialog

### Community 56 - "SlideContainer"
Cohesion: 0.17
Nodes (3): test_slide_container_sizing_and_transitions(), SlideContainer, _on_done()

### Community 58 - "startup_utils.py"
Cohesion: 0.05
Nodes (22): test_apply_high_dpi_policy_saved_scale(), test_autostart_lifecycle_cross_platform(), test_excepthook_and_sigint_handlers(), test_platform_env_and_handlers(), SingleInstanceLockTest, apply_high_dpi_policy(), apply_language_from_settings(), desktop_file_name() (+14 more)

### Community 59 - "Native Startup Events"
Cohesion: 0.14
Nodes (5): _make_msg(), __new__(), test_tray_and_power_native_filters(), LinuxDBusPowerNetworkFilter, _subscribe_dbus_signal()

### Community 62 - "TaskbarView"
Cohesion: 0.14
Nodes (3): test_keyboard_nav_and_search_respect_reduced_motion(), test_ctrl_f_search_toggle_and_focus(), TaskbarView

### Community 63 - "Linux Installer"
Cohesion: 0.22
Nodes (22): checksum_for(), choose_variant(), die(), download(), human_size(), info(), install_app(), install_source() (+14 more)

### Community 64 - "Routing List Virtualization"
Cohesion: 0.09
Nodes (14): _make_rules(), test_virtualizer_apply_theme(), test_virtualizer_empty_list(), test_virtualizer_interactions_and_events(), test_virtualizer_large_list_slicing_and_geometry(), test_virtualizer_row_recycling_and_pool(), test_virtualizer_small_list_no_spacers(), test_shared_fonts_across_animated_radio_buttons() (+6 more)

### Community 65 - "Dependabot Configuration"
Cohesion: 0.09
Nodes (21): patterns, prefix, prefix-development, default-days, actions, python-minor-patch, patterns, update-types (+13 more)

### Community 66 - "Main Power Button"
Cohesion: 0.12
Nodes (3): test_power_click_cancel_and_hide(), test_reduced_motion_classic_controls(), HeroPowerButton

### Community 68 - "Ping List Reordering"
Cohesion: 0.15
Nodes (3): PingReorder, _Row, row_identity()

### Community 69 - "Animated Copy Button"
Cohesion: 0.08
Nodes (3): _AccentCard, _lerp_color(), _MorphCopyButton

### Community 70 - "_PinnedHTTPSConnection"
Cohesion: 0.18
Nodes (3): test_pinned_connection_tcp_to_ip_tls_to_hostname(), _PinnedHTTPSConnection, _PinnedHTTPSHandler

### Community 72 - "Multihop Selection"
Cohesion: 0.24
Nodes (14): item_by_key(), node(), test_alt_click_selects_and_clears_without_touching_live_connection(), test_alt_on_ping_animation_surface_does_not_dispatch_ordinary_click(), test_alt_x_clears_prepared_pair(), test_configure_shortcut_is_gone_and_status_badge_is_not_an_action(), test_connect_rechecks_both_hops_for_xray_bridge(), test_draft_dialog_does_not_offer_live_connection_swap() (+6 more)

### Community 73 - "Routing Import Dialog"
Cohesion: 0.10
Nodes (4): test_routing_import_dialog_text_and_file(), get_file_dialog_style(), prepare_file_dialog_theme(), RoutingImportDialog

### Community 74 - "hashlib"
Cohesion: 0.10
Nodes (14): acquire(), main(), g(), pack(), run(), sha(), test_unpinned_url_rejected_before_fetch(), test_modified_helper_and_packaged_app_never_offer_root_commands() (+6 more)

### Community 75 - "Toggle Switch Motion"
Cohesion: 0.10
Nodes (3): test_switch_handles_rapid_second_click(), AnimatedToggleSwitch, _lerp_color()

### Community 78 - "TunToggleBar"
Cohesion: 0.08
Nodes (4): _qapp_available(), test_header_buttons_emit(), HeaderBar, TunToggleBar

### Community 79 - "Ping Animation Tests"
Cohesion: 0.15
Nodes (8): _FakeBatchJob, _make_window(), _qapp_available(), _srv(), test_main_window_reentry_guards(), test_panel_ping_all_flow_and_hidden_row(), __init__(), test_ping_result_matches_by_identity_across_rebind()

### Community 81 - "Windows Job Objects"
Cohesion: 0.18
Nodes (7): WinJobTest, assign_process_to_job(), get_engine_job_object(), _get_kernel32(), _IO_COUNTERS, _JOBOBJECT_BASIC_LIMIT_INFORMATION, _JOBOBJECT_EXTENDED_LIMIT_INFORMATION

### Community 82 - "SubscriptionManager"
Cohesion: 0.04
Nodes (24): _link(), test_subscription_add_remote_title_and_deduplication(), test_subscription_update_remote_title_and_custom_overrides(), test_subscription_import_drops_insecure_flag(), test_subscription_pinned_cert_does_not_disable_singbox_tls(), _capture_req_urlopen(), _finish_subscription_batch(), _header() (+16 more)

### Community 83 - "awg_linux_runtime.py"
Cohesion: 0.11
Nodes (25): test_awg_claims_only_the_authenticated_pinned_socket(), test_awg_keeps_socket_if_process_exit_is_not_confirmed(), test_awg_never_sends_config_to_foreign_uapi_peer(), test_awg_published_build_requires_exact_bytes_in_app_and_helper(), test_awg_reads_live_uapi_counters_without_using_proxy_probe(), test_awg_refuses_earlier_host_policy_rules(), test_awg_rejects_unknown_build_even_at_trusted_location(), test_awg_requires_privilege_before_touching_processes() (+17 more)

### Community 84 - "Server"
Cohesion: 0.06
Nodes (34): main_win(), test_singbox_tun_custom_dns(), test_xray_custom_dns(), test_xray_rejects_dot_dns(), TestHysteria2LinkParser, TestSingBoxHysteria2Config, TestServerModelRoundTrip, test_server_model_formats_and_serialization() (+26 more)

### Community 87 - "run_app"
Cohesion: 0.43
Nodes (5): blocked(), request(), run_app(), assert_resolved_egress(), server()

### Community 89 - "theme.py"
Cohesion: 0.09
Nodes (10): apply_theme_tokens(), lerp_color_hex(), lerp_theme_tokens(), theme_tokens(), ThemeSnapshotFade, _delinearize(), _linearize(), clear_cache() (+2 more)

### Community 90 - "Shared Test Fixtures"
Cohesion: 0.13
Nodes (7): _disable_sub_auto_update(), _drain_qt_threadpool(), _forbid_privileged_commands(), guarded(), _isolate_app_config_dir(), _mock_system_tray_and_elevation(), qapp()

### Community 91 - "test_screen_settings.py"
Cohesion: 0.11
Nodes (12): test_settings_screen_lan_section_and_qr_dialog(), test_settings_screen_notifications_toggles_and_live_values(), test_settings_screen_card_routing_theme(), test_settings_screen_routing_section(), _qapp_available(), test_appearance_scale_control_persists_value(), test_appearance_section_theme_spec_and_swatches(), test_connection_section_engine_and_dns_combos() (+4 more)

### Community 92 - "ServerListPanel"
Cohesion: 0.08
Nodes (13): _qapp_available(), test_expanding_large_middle_group_keeps_rows_in_order(), test_group_reveal_reverses_with_chevron(), test_grouped_search_filters_each_group_once(), test_server_row_reuses_text_without_country_tiles(), test_virtual_rows_across_collapsed_headers_and_middle_expansion(), test_virtualization_ping_result_updates_when_scrolled_into_view(), test_virtualization_rebinds_only_rows_entering_the_window() (+5 more)

### Community 94 - "Desktop Features and Security"
Cohesion: 0.14
Nodes (18): MPL-2.0, Wintun License, Local profile data, TUN permissions, LAN Proxy Gateway, Linux Polkit authorization, Local SOCKS5 and HTTP proxy, Material 3 (+10 more)

### Community 95 - "message_box.py"
Cohesion: 0.11
Nodes (11): _Response, test_experiments_linux_uses_published_pin_and_keeps_existing_file(), test_experiments_saves_verified_package(), test_invalid_download_leaves_original_file_and_no_partial(), test_linux_engine_prerelease_is_not_a_desktop_update(), test_pinned_packages_are_platform_specific(), get_card_stylesheet(), get_icon_style() (+3 more)

### Community 96 - "subscription_store.py"
Cohesion: 0.04
Nodes (48): _b64_encode(), _make_aead2022_link(), _make_legacy_link(), _make_sip002_link(), test_sip008_json_parsing_and_security(), test_ss_parser_plugins_and_decoding(), test_subscription_metadata_and_description(), _mock_resp() (+40 more)

### Community 97 - "grant_tun_capabilities"
Cohesion: 0.18
Nodes (6): _make_getcap_output(), fake_run(), TestCapabilities, grant_tun_capabilities(), has_tun_capabilities(), _which()

### Community 98 - "ConnectionManager"
Cohesion: 0.10
Nodes (8): test_awg_retry_blocks_a_different_target_but_not_its_own_profile(), test_guard_activated_while_waiting_for_handshake_is_not_modified(), test_native_session_waits_for_peer_not_socks(), ConnectionManagerProbeTest, test_tun_retry_does_not_restore_spent_retry_budget(), test_failed_chain_start_cannot_retry_exit_on_its_own(), test_manager_retry_reuses_both_nodes_and_never_downgrades(), ConnectionManager

### Community 99 - "Tray Menu Tests"
Cohesion: 0.09
Nodes (13): main_win(), _qapp_available(), main_win(), main_win(), _menu_texts(), _walk(), _qapp_available(), test_collapse_toggle_does_not_rebuild_tray_menu() (+5 more)

### Community 100 - "awg_http_app_netns.py"
Cohesion: 0.07
Nodes (33): checked_lab_path(), fetch(), main(), namespace_run(), pinned_binary(), preflight(), prepare_namespace(), run_app() (+25 more)

### Community 101 - "test_killswitch.py"
Cohesion: 0.15
Nodes (12): answer(), guard(), test_bad_answer_does_not_trigger_plain_dns_fallback(), test_bootstrap_follows_only_matching_answer_chain(), test_malformed_and_local_names_never_leave_the_process(), test_singleton_and_no_privileges(), _answer(), endpoint_literal() (+4 more)

### Community 102 - "test_tray_pause.py"
Cohesion: 0.12
Nodes (4): pause_context(), test_kill_switch_blocks_pause_and_never_touches_rules(), test_tray_pause_uses_exact_active_server_even_if_other_row_selected(), test_unavailable_target_cancels_pause_without_changing_servers()

### Community 103 - "platform_utils.py"
Cohesion: 0.07
Nodes (31): test_check_tun_capabilities(), test_files_match(), test_get_log_dir_is_inside_config_dir_on_linux(), test_grant_tun_capabilities_and_polkit(), test_grant_tun_capabilities_copies_from_read_only_appimage(), test_grant_tun_capabilities_syncs_from_appdir_when_passed_config_path(), test_grant_tun_capabilities_updates_when_sha256_differs_same_size(), test_grant_tun_capabilities_windows_missing_statvfs() (+23 more)

### Community 105 - "awg_windows.py"
Cohesion: 0.19
Nodes (19): test_binary_provenance_checks_every_installed_component(), check_host_installation(), _check_path_security(), check_usable(), _file_sha256(), find_binary(), _make_config_dir(), _powershell() (+11 more)

### Community 106 - "test_singbox_version.py"
Cohesion: 0.17
Nodes (9): test_get_singbox_version_no_binary(), test_get_singbox_version_parses_stdout(), test_get_singbox_version_unknown_on_failure(), test_is_singbox_version_supported(), test_parse_singbox_version_invalid(), test_parse_singbox_version_supported_formats(), get_singbox_version(), is_singbox_version_supported() (+1 more)

### Community 109 - "ElidedLabel"
Cohesion: 0.06
Nodes (5): CardActiveServer, _SmoothTile, ChevronView, ElidedLabel, RoutingSectionHeader

### Community 111 - ".apply_theme"
Cohesion: 0.21
Nodes (6): _harmonize_hue(), tone(), _palette_tone(), _piecewise_value(), _rotated_hue(), _sanitize_degrees()

### Community 112 - "RoutingRuleRow"
Cohesion: 0.12
Nodes (9): test_favicon_resolver_offline(), test_favicon_resolver_privacy_rules(), test_favicon_resolver_thread_safety_signals(), test_favicon_safe_filename_windows_chars(), test_favicon_uses_larger_ico_frame(), test_routing_rule_row_app_subtitle(), _color_alpha(), RoutingRuleRow (+1 more)

### Community 114 - "Third-party Licensing"
Cohesion: 0.22
Nodes (10): GPL-3.0, Material Design Symbols, MIT License, PySide6 and Qt 6, Third-party licenses, Лицензии стороннего ПО, Acceptable use, Terms of service (+2 more)

### Community 115 - "QColor"
Cohesion: 0.15
Nodes (4): _coerce_seed(), get_portal_accent_color(), _parse_portal_accent_color(), _unwrap_dbus_variant()

### Community 116 - "test_clash_traffic.py"
Cohesion: 0.21
Nodes (7): _app(), test_format_speed_units(), test_screen_main_traffic_widget_setting_toggle(), test_screen_main_traffic_widget_visibility_and_position(), test_traffic_speed_widget_updates_and_resets(), TrafficSpeedWidget, format_speed()

### Community 117 - "find_overlay_target"
Cohesion: 0.14
Nodes (8): _build_qr_overlay_dialog(), mousePressEvent(), paintEvent(), _qr_image(), show_lan_qr_dialog(), _copy_uri(), show_server_qr_dialog(), find_overlay_target()

### Community 118 - ".auto_import_from_clipboard"
Cohesion: 0.20
Nodes (4): test_ctrl_v_auto_import_empty_clipboard(), test_ctrl_v_auto_import_valid_server(), test_ctrl_v_inside_line_edit_performs_paste_without_import(), test_ctrl_v_switches_to_main_tab_when_on_settings()

### Community 119 - "async_ping_server_job"
Cohesion: 0.09
Nodes (13): _Socks5TestServer, test_async_hysteria2_falls_back_to_tcp_when_quic_fails(), _run(), test_async_ping_all_checks_proxy_ready_once_per_batch(), test_async_ping_all_direct_by_default_ignores_socks5(), test_async_ping_jobs_and_batch(), test_async_ping_server_job_bounded_by_eff_timeout(), test_async_ping_server_job_silent_socks_bounded_by_single_timeout() (+5 more)

### Community 120 - "Desktop Engineering Guidelines"
Cohesion: 0.25
Nodes (6): Desktop engineering rules, Graphify code navigation, Proxy DNS routing, Contributing, Offscreen Qt tests, HTTPS subscriptions

### Community 121 - "Dashboard Screenshot"
Cohesion: 0.22
Nodes (9): Search magnifier, Speedometer dial, World map globe, Speed gauge, Home tab, Disconnected proxy and TUN switch, Server protocol and latency, Socksicle server list (+1 more)

### Community 122 - "get_engine"
Cohesion: 0.14
Nodes (7): test_native_cleanup_failure_blocks_replacement(), ConnectionManagerApplySettingsTest, ConnectionManagerInitTest, ConnectionManagerSwitchEngineTest, test_connection_manager_applies_and_carries_over_lan_settings(), get_engine(), switch_engine()

### Community 123 - "server_identity"
Cohesion: 0.14
Nodes (18): _share_link(), test_awg_same_server_or_fresh_connection_does_not_show_switch_dialog(), test_awg_start_refuses_guard_before_queue(), test_awg_switch_clears_the_rejected_radio_when_active_is_hidden(), test_awg_switch_requires_manual_disconnect(), test_awg_worker_rejection_restores_selection_and_shows_dialog(), test_clipboard_import_rejects_disabled_then_imports_profile(), test_legacy_reconnect_does_not_grant_capabilities_to_retained_awg_engine() (+10 more)

### Community 124 - "awg_profile.py"
Cohesion: 0.22
Nodes (15): _addresses(), AwgProfile, AwgProfileError, _check_protocol_combinations(), _endpoint(), _ends(), _from_fields(), _hex_key() (+7 more)

### Community 126 - "RoutingProfileBar"
Cohesion: 0.13
Nodes (7): test_routing_profile_bar_import_action_invalid_json(), test_routing_profile_bar_import_action_success(), test_routing_profile_bar_initialization(), test_routing_profile_bar_new_profile_action(), test_format_routing_error(), RoutingProfileBar, format_routing_error()

### Community 127 - "parse_awg_profile"
Cohesion: 0.19
Nodes (18): _encode(), _link(), test_bad_connection_link(), test_bad_native_input(), test_beta_protocol_bounds(), test_beta_refuses_unverified_modern_combination_without_stripping_fields(), test_documented_packet_template_roundtrips(), test_dual_stack_round_trip() (+10 more)

### Community 128 - "ping.py"
Cohesion: 0.11
Nodes (20): _auto_cleanup_ping_servers(), test_async_socks5_probes(), test_http_probe_status_line_validation(), test_parse_ping_url_rejects_invalid_input(), test_parse_ping_url_variants(), test_ping_methods_and_dispatch(), async_http_ping_via_socks5_once(), async_socks5_proxy_ready() (+12 more)

### Community 131 - "hct.py"
Cohesion: 0.42
Nodes (6): _default_viewing_conditions(), hct_to_rgb(), _matmul(), _ViewingConditions, _xyz_from_jch(), _y_from_lstar()

### Community 132 - "Privacy and Subscriptions"
Cohesion: 0.29
Nodes (7): External subscription updates, Local installation ID, Network traffic no-logs policy, Privacy policy, Voluntary diagnostic sharing, Политика конфиденциальности, Independent subscription providers

### Community 133 - "Windows OTA Updates"
Cohesion: 0.29
Nodes (4): Update rollback, utils.ota_bundle, Windows modular OTA, GitHub Releases

### Community 134 - "_ToggleJob"
Cohesion: 0.12
Nodes (4): test_connection_dispatch_and_threading_contract(), _PauseJob, _ShutdownJob, _ToggleJob

### Community 137 - "About Screen Preview"
Cohesion: 0.33
Nodes (6): About information tab, Device and core versions, Socksicle About screen, Support logs, TwinSock key for tws3 links, Purple Socksicle emblem

### Community 138 - "Settings Screen Preview"
Cohesion: 0.33
Nodes (6): Settings gear tab, Appearance and notifications, Connection and routing, Ping and subscription settings, Socksicle settings screen, Tunnel and LAN proxy

### Community 139 - "test_xray_bridge_switch.py"
Cohesion: 0.16
Nodes (14): child(), live_bridge(), profile(), test_bridge_replacement_preserves_singbox_and_rolls_back(), launch(), test_does_not_probe_listener_owned_by_another_process(), test_experiment_switch_is_not_rendered_on_windows(), test_experiment_switch_saves_setting_without_touching_live_connection() (+6 more)

### Community 140 - "M3ThemeTest"
Cohesion: 0.14
Nodes (4): M3ThemeTest, XDGPortalThemeTest, get_portal_color_scheme(), read_portal_setting()

### Community 141 - "killswitch_linux_netns.py"
Cohesion: 0.19
Nodes (8): assert_echo(), assert_traffic(), assert_tunnel_process_loss(), configure(), ip(), peer(), run_client(), udp_socket()

### Community 142 - "test_theme.py"
Cohesion: 0.17
Nodes (11): test_amoled_palette_is_pure_monochrome(), test_custom_seed_resolution(), test_hct_blue_seed_keeps_its_hue_in_palette(), test_hct_matches_material_reference(), test_hct_to_rgb_gamut_and_round_trip(), test_matugen_import_harmonization_and_status_tokens(), test_yellow_and_gold_seed_preserves_chroma(), _lstar_from_y() (+3 more)

### Community 145 - "check-kill-switch-lab.py"
Cohesion: 0.17
Nodes (14): checked_powershell(), dns_query(), expect_blocked(), guard(), guest(), peer(), record(), tcp() (+6 more)

### Community 148 - "build_config"
Cohesion: 0.36
Nodes (3): TestBuildConfig, build_config(), local_rule_sets()

### Community 152 - "LinuxAwgTunnel"
Cohesion: 0.29
Nodes (8): client(), test_denied_authorization_never_sends_profile(), test_linux_adapter_does_not_latch_pre_network_refusal(), test_linux_adapter_latches_cleanup_failure_and_refuses_replacement(), test_normal_user_launches_only_trusted_helper_and_sends_config_after_auth(), test_old_linux_helper_abi_never_receives_profile(), LinuxAwgTunnel, _reply()

### Community 157 - ".import_from_text"
Cohesion: 0.10
Nodes (8): test_show_add_dialog_adds_server(), _sized_resp(), test_continue_imports_explicit_lan_subscription_once(), proceed(), respond(), test_http_import_requires_one_time_consent(), respond(), StandardButton

### Community 159 - "AmneziaWG Beta distribution"
Cohesion: 0.14
Nodes (12): Configuration and logs, Installation and source setup, Protocol support, Socksicle Desktop reference, Using your own proxy engines, AmneziaWG Beta distribution, First use, Linux (+4 more)

### Community 208 - ".toggle"
Cohesion: 0.10
Nodes (8): test_guard_enabled_during_native_preflight_never_arms_or_downgrades(), preflight(), test_guard_retained_by_another_process_blocks_native(), test_refusal_precedes_any_switch_or_protection_change(), test_unavailable_binary_never_starts_another_engine(), _StartOkEngine, test_connect_disconnect_updates_the_ui(), ConnectionManagerToggleTest

### Community 209 - "AwgPackage"
Cohesion: 0.20
Nodes (4): package(), _AwgDownloadJob, _AwgDownloadSignals, AwgPackage

### Community 210 - "test_awg_windows.py"
Cohesion: 0.15
Nodes (5): test_create_timeout_cleans_up_only_its_registered_image(), timed_out_after_create(), test_stats_rejects_malformed_counter_output(), tunnel(), sc()

### Community 211 - "multihop_colors.py"
Cohesion: 0.38
Nodes (3): _exit_palette(), _hct(), role_colors()

### Community 212 - "write_pid_marker"
Cohesion: 0.23
Nodes (6): MarkerTest, marker_path(), read_pid_marker(), remove_pid_marker(), _state_dir(), write_pid_marker()

### Community 213 - "_extract_dominant_color_from_image"
Cohesion: 0.21
Nodes (5): test_dislike_analyzer(), test_dominant_color_extraction(), DislikeAnalyzer, _calculate_image_colorfulness(), _extract_dominant_color_from_image()

### Community 214 - "test_killswitch_config_v2.py"
Cohesion: 0.36
Nodes (9): guarded_engine(), test_guard_rejects_invalid_endpoint(), test_guarded_multihop_limits_physical_dial_to_entry_and_ipv6(), test_guarded_split_routes_can_reject_but_not_go_direct(), test_guarded_start_rejects_unsupported_before_any_subprocess(), test_guarded_tun_only_dials_pinned_endpoint_and_remote_dns(), test_native_udp_transports_have_a_udp_only_physical_endpoint(), vless() (+1 more)

### Community 218 - "get_primary_lan_ip"
Cohesion: 0.17
Nodes (5): test_build_socks5_uri_and_password_generation(), test_lan_ip_discovery_prefers_default_route_ip(), build_socks5_uri(), generate_lan_password(), get_primary_lan_ip()

### Community 221 - "async_direct_http_ping"
Cohesion: 0.10
Nodes (9): _RawListener, test_async_direct_http_ping_headers_and_failure(), _run(), test_async_direct_pings(), async_direct_http_ping(), async_direct_quic_ping(), async_direct_tcp_ping(), _run_probe() (+1 more)

### Community 222 - "isolated_runtime"
Cohesion: 0.18
Nodes (6): isolated_runtime(), route_output(), test_rejects_duplicate_tunnel_address_before_process_start(), occupied_address(), test_rollback_removes_only_successfully_added_rule(), fail_ipv6_route()

### Community 223 - "test_notifications.py"
Cohesion: 0.22
Nodes (3): _qapp_available(), test_ctrl_r_when_no_subscriptions(), NotificationType

### Community 224 - ".test_port_availability_and_selection"
Cohesion: 0.20
Nodes (3): FreePortTest, pick_free_port(), port_available()

### Community 226 - "_find_binary"
Cohesion: 0.16
Nodes (8): EngineBinaryDiscoveryAndUsabilityTest, _magic_for_this_platform(), _make_file(), _binary_name(), _find_binary(), _local_bin_subdir(), _binary_name(), _binary_name()

### Community 231 - "get_linux_wallpaper_accent_color"
Cohesion: 0.25
Nodes (4): _detect_linux_wallpaper_path(), get_linux_wallpaper_accent_color(), _get_preferred_scheme_type(), _normalize_matugen_scheme_type()

### Community 232 - "_conflict_manager"
Cohesion: 0.29
Nodes (3): _conflict_manager(), _StubEngine, test_tun_conflict_retry_lifecycle()

### Community 234 - "run_inside"
Cohesion: 0.40
Nodes (4): expect(), ip(), run_inside(), network_state()

### Community 235 - "MultiHopDialog"
Cohesion: 0.60
Nodes (3): test_keyboard_dialog_can_apply_prefilled_pair_without_connecting(), test_dialog_requires_distinct_hops_and_preserves_choice(), MultiHopDialog

## Knowledge Gaps
- **90 isolated node(s):** `socksicle`, `ipv4`, `ipv6`, `v6`, `value` (+85 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1697 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **107 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tr()` connect `tr` to `routing_profile_bar.py`, `pyside6_qtcore`, `server_list_panel.py`, `Proxy Link Parsing`, `main_window.py`, `Settings and Server Sorting`, `AddRoutingRuleDialog`, `RoundedWindow`, `EditSubscriptionDialog`, `KillSwitchManager`, `UpdateDialog`, `icon_resolver.py`, `main.py`, `XrayEngine`, `screen_about.py`, `test_killswitch_connection_v2.py`, `Proxy Engine Lifecycle`, `SingBoxEngine`, `Tray and Overlay Widgets`, `singbox_config.py`, `json`, `Server Row Rendering`, `test_routing.py`, `.toggle_connection`, `twinsock.py`, `._setup_ui`, `NotificationManager`, `test_routing_profile_bar.py`, `Floating Action Buttons`, `Server Import Dialog`, `startup_utils.py`, `Animated Radio Buttons`, `ScreenMain`, `TaskbarView`, `Multihop Selection`, `Routing Import Dialog`, `hashlib`, `TunToggleBar`, `SubscriptionManager`, `Server`, `Telemetry Card`, `Server Filter Tabs`, `test_screen_settings.py`, `message_box.py`, `subscription_store.py`, `ConnectionManager`, `test_killswitch.py`, `platform_utils.py`, `._handle_process_stopped`, `RoutingExportDialog`, `ElidedLabel`, `RoutingRuleRow`, `find_overlay_target`, `get_engine`, `server_identity`, `RoutingProfileBar`, `._build_appearance`, `._toggle_locked`, `test_xray_bridge_switch.py`, `._add_button_internal`, `._on_setting_value_changed`, `AmneziaWGEngine`, `.import_from_text`, `.toggle`, `AwgPackage`, `humanize_error`, `get_primary_lan_ip`, `test_notifications.py`, `MultiHopDialog`, `.apply_theme`, `.test_engine_propagation_and_cert_hint`?**
  _High betweenness centrality (0.163) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `Server` (e.g. with `ResolveEngineRoutingTest` and `TestHysteria2LinkParser`) actually correct?**
  _`Server` has 29 INFERRED edges - model-reasoned connections that need verification._
- **What connects `socksicle`, `ipv4`, `ipv6` to the rest of the system?**
  _90 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `kill_switch.cpp` be split into smaller, more focused modules?**
  _Cohesion score 0.06196291270918137 - nodes in this community are weakly interconnected._
- **Why does `SettingsScreen` connect `Settings and Server Sorting` to `test_lan_proxy.py`, `pyside6_qtcore`, `tr`, `main_window.py`, `RoundedWindow`, `screen_about.py`, `Tray and Overlay Widgets`, `test_smart_search.py`, `test_updater.py`, `Server Row Rendering`, `test_routing.py`, `._setup_ui`, `test_routing_profile_bar.py`, `_SettingsComboBox`, `Toggle Switch Motion`, `SlideDeck`, `test_screen_settings.py`, `._build_appearance`, `AwgPackage`, `get_primary_lan_ip`, `test_notifications.py`, `MultiHopDialog`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `M3Theme` (e.g. with `ColorPickerDialogTest` and `M3ThemeTest`) actually correct?**
  _`M3Theme` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_connection_manager.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08064516129032258 - nodes in this community are weakly interconnected._