# Graph Report - Socksicle  (2026-12-19)

## Corpus Check
- 213 files · ~203,050 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 2, .graphify-bak 1, .policy 1)

## Summary
- 4668 nodes · 12245 edges · 228 communities (123 shown, 105 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1099 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `07fced85`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- kill_switch.cpp
- start_linux_death_guard
- test_lan_proxy.py
- ConnectionManager
- test_ping_reorder_motion.py
- ping.py
- pyside6_qtcore
- set_language
- GroupHeaderCard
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
- check-kill-switch-lab.py
- ScreenAbout
- FaviconResolver
- main
- test_xray_configs.py
- killswitch_linux.py
- ScreenAbout
- screen_about.py
- test_killswitch_connection_v2.py
- Proxy Engine Lifecycle
- .start
- Tray and Overlay Widgets
- Color Picker
- singbox_config.py
- THP Subscription Processing
- test_smart_search.py
- pytest
- EngineType
- Test Workflow
- Server Row Rendering
- BottomFadeOverlay
- test_routing.py
- test_singbox_configs.py
- Release Workflow
- Slot
- _generate_config
- twinsock.py
- .apply_theme
- test_notifications.py
- VLESS Links
- Floating Taskbar
- test_single_instance.py
- Routing Screen Persistence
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
- subscription_fetch.py
- _SettingsComboBox
- Multihop Selection
- Routing Import Dialog
- main.py
- Toggle Switch Motion
- SlideDeck
- Virtual Server Groups
- TunToggleBar
- Ping Animation Tests
- Profile Name Dialog
- Windows Job Objects
- SubscriptionManager
- ProxyProtocol
- ProxyProtocol
- Telemetry Card
- Material Scroll Area
- killswitch_app_netns.py
- Server Filter Tabs
- ThemeSnapshotFade
- Shared Test Fixtures
- M3Theme
- .refresh
- Connection Logs
- Desktop Features and Security
- screen_about.py
- subscription_store.py
- linux_tun.py
- SegmentedPillBar
- Tray Menu Tests
- Circular Avatar Cache
- killswitch.py
- test_tray_pause.py
- grant_tun_capabilities
- OptionCard
- theme.py
- test_singbox_version.py
- ConnectionManager
- test_routing_profile_bar.py
- CardActiveServer
- ExpressiveStack
- theme.py
- pathlib
- WavyLinearProgressBar
- Third-party Licensing
- .apply_theme
- test_clash_traffic.py
- show_lan_qr_dialog
- .auto_import_from_clipboard
- async_ping_server_job
- Desktop Engineering Guidelines
- Dashboard Screenshot
- ElidedLabel
- sys
- ChevronView
- GroupReveal
- ServerListPanel
- test_reduced_motion_classic_controls
- test_ping.py
- ThemeSwatchButton
- .from_link
- hct.py
- Privacy and Subscriptions
- Windows OTA Updates
- test_main_window_tun.py
- write_config
- _HwidField
- About Screen Preview
- Settings Screen Preview
- test_twinsock.py
- read_portal_setting
- killswitch_linux_netns.py
- test_theme.py
- SingBoxDaemon
- SingBoxControlAPI
- show_backend_missing
- _OverlayPill
- Wintun Permissions
- build_config
- download_archive
- Connection Toggle Shortcut
- test_subscription_multinode.py
- test_subscription_ui_and_management_flow
- _ArrowIcon
- _Socks5RateLimitedServer
- Settings Card Spacing
- _QuicPingProtocol
- _SafeRedirectHandler
- AsyncBatchPingJob
- _SmoothTile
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
- _StartOkEngine
- .refresh_data
- app_icon
- multihop_colors.py
- test_thp_probe_sync_scenarios
- test_classic_motion.py
- _lerp_color
- Windows Kill Switch backend
- humanize_error
- .__init__
- TestControlAPI
- build_pre_match_rules
- _RawListener
- test_clash_traffic_monitor_handles_closed_fp_attribute_error
- test_async_ping_all_direct_by_default_ignores_socks5
- _FakeProc
- singbox_engine.py
- test_tun_polkit_rule_guards_ppid

## God Nodes (most connected - your core abstractions)
1. `tr()` - 303 edges
2. `M3Theme` - 162 edges
3. `Server` - 154 edges
4. `RoundedWindow` - 130 edges
5. `ConnectionManager` - 107 edges
6. `SettingsScreen` - 105 edges
7. `ProxyProtocol` - 97 edges
8. `MessageBox` - 88 edges
9. `SingBoxEngine` - 73 edges
10. `RoutingRule` - 60 edges

## Surprising Connections (you probably didn't know these)
- `RoundedWindow` --uses--> `ConnectionManager`  [INFERRED]
  ui/main_window.py → utils/connection_manager.py
- `RoutingProfileBar` --uses--> `RoutingConfigError`  [INFERRED]
  ui/routing_profile_bar.py → utils/routing_rules.py
- `RoutingProfileBar` --uses--> `M3Theme`  [INFERRED]
  ui/routing_profile_bar.py → utils/theme.py
- `RoutingImportDialog` --uses--> `RoutingConfigError`  [INFERRED]
  ui/routing_import_dialog.py → utils/routing_rules.py
- `M3ThemeTest` --uses--> `M3Theme`  [INFERRED]
  tests/test_theme.py → utils/theme.py

## Import Cycles
- 2-file cycle: `utils/routing_profiles.py -> utils/routing_rules.py -> utils/routing_profiles.py`

## Communities (228 total, 105 thin omitted)

### Community 0 - "kill_switch.cpp"
Cohesion: 0.06
Nodes (27): Address, ipv4, ipv6, v6, app(), AppId, value, Condition (+19 more)

### Community 1 - "start_linux_death_guard"
Cohesion: 0.13
Nodes (6): LinuxDeathGuardTest, launcher(), LinuxDeathGuard, _resolve_guard_cmd(), start_linux_death_guard(), stop_linux_death_guard()

### Community 2 - "test_lan_proxy.py"
Cohesion: 0.14
Nodes (15): _sample_server(), test_build_socks5_uri_and_password_generation(), test_lan_ip_discovery_filters_loopback_linklocal_and_tun(), test_lan_ip_discovery_prefers_default_route_ip(), test_singbox_and_xray_reject_invalid_lan_config(), test_singbox_lan_inbound_disabled_noauth_and_auth(), test_xray_lan_inbound_noauth_and_auth(), _generate_config() (+7 more)

### Community 3 - "ConnectionManager"
Cohesion: 0.06
Nodes (22): test_connect_disconnect_updates_the_ui(), ConnectionManagerApplySettingsTest, ConnectionManagerDisconnectTest, ConnectionManagerInitTest, ConnectionManagerPingTest, ConnectionManagerProbeTest, ConnectionManagerSwitchEngineTest, ConnectionManagerToggleSerializationTest (+14 more)

### Community 4 - "test_ping_reorder_motion.py"
Cohesion: 0.40
Nodes (7): prepare(), respond(), test_actually_reorders_and_click_tracks_painted_row(), test_keyboard_and_results_pending_choose_current_row(), test_offscreen_reorder_keeps_active_widgets(), test_reduced_motion_and_non_ping_sort(), test_virtualized_scroll_and_filter_interrupt()

### Community 5 - "ping.py"
Cohesion: 0.11
Nodes (14): test_async_socks5_probes(), test_thp_dns_timeout_does_not_poison_cache(), async_direct_quic_ping(), async_http_ping_via_socks5_once(), async_ping_all(), async_socks5_proxy_ready(), async_tcp_connect_ping_via_socks5(), _build_http_request() (+6 more)

### Community 6 - "pyside6_qtcore"
Cohesion: 0.05
Nodes (20): fluid_easing(), motion_enabled(), spatial_easing(), is_multihop_gesture(), FloatingAddButton, FloatingSearchButton, apply_m3_scrollbar(), get_m3_scrollbar_stylesheet() (+12 more)

### Community 7 - "set_language"
Cohesion: 0.05
Nodes (24): _format_signature(), _restore_language(), test_i18n_catalogs_integrity(), test_live_language_switch_retranslates_open_settings_and_navigation(), test_lookup_fallbacks_and_plural_rules(), _used_tr_keys(), test_kill_switch_disable_persists_only_after_success(), test_kill_switch_does_not_enable_during_queued_connect() (+16 more)

### Community 8 - "GroupHeaderCard"
Cohesion: 0.08
Nodes (3): GroupHeaderCard, _solid_icon(), WidgetPool

### Community 9 - "Proxy Link Parsing"
Cohesion: 0.07
Nodes (27): _b64_encode(), _b64_encode_json(), TestFromLinkBackwardCompat, TestOptimizations, TestParseHysteria2Link, TestParseTrojanLink, TestParseTuicLink, TestParseVlessLink (+19 more)

### Community 10 - "message_box.py"
Cohesion: 0.08
Nodes (23): test_apply_hyprland_window_rules(), test_configure_main_window_floating(), test_configure_main_window_tiling(), test_default_window_size_scales_for_desktop_and_compact(), test_floating_desktops(), test_get_resize_edge(), test_hyprland_reload_restores_main_window_float(), test_override_env() (+15 more)

### Community 11 - "test_proc_guard.py"
Cohesion: 0.12
Nodes (7): EngineMetadataAndTargetTest, EngineIntegrationTest, _free_port(), importlib_rmtree(), MarkerTest, XrayEngineClassTest, XrayEngine

### Community 13 - "os"
Cohesion: 0.07
Nodes (26): CleanupTest, FreePortTest, ProcessLivenessPlatformTest, _sleep_proc(), _secure_config_file(), cleanup_stale_engines(), _is_zombie(), _kernel32() (+18 more)

### Community 14 - "updater.py"
Cohesion: 0.11
Nodes (23): build_bundle(), main(), exact_version(), module_files(), parse_manifest(), runtime_id(), safe_child(), sha256_file() (+15 more)

### Community 15 - "MessageBox"
Cohesion: 0.05
Nodes (11): MessageBox, apply_button_style(), BadgeWidget, ButtonRole, get_card_stylesheet(), get_icon_style(), Icon, _parse_badge_color() (+3 more)

### Community 16 - "AddRoutingRuleDialog"
Cohesion: 0.13
Nodes (3): test_add_routing_rule_dialog(), AddRoutingRuleDialog, _create_input()

### Community 17 - "RoundedWindow"
Cohesion: 0.06
Nodes (12): test_dashboard_has_no_summary_or_ip_even_with_saved_card_options(), test_experiment_gate_does_not_replace_saved_window_geometry(), test_experiment_hidden_at_start_even_if_saved(), test_guarded_wake_ignores_late_completion_after_manual_cancel(), test_guarded_wake_waits_for_teardown_before_scheduling_reconnect(), test_sub_update_failed_modal_suppression(), test_ctrl_r_refreshes_selected_subscription(), test_ctrl_r_suppressed_when_focus_in_line_edit() (+4 more)

### Community 18 - "EditSubscriptionDialog"
Cohesion: 0.14
Nodes (3): EditSubscriptionDialog, _toggle_desc(), resolve_group_icon()

### Community 19 - "KillSwitchManager"
Cohesion: 0.16
Nodes (14): assert_application_crash(), guard(), node(), test_bootstrap_exception_only_during_lookup(), test_debug_launch_never_claims_another_guard(), test_failed_bootstrap_leaves_blank_deny(), test_failed_remove_keeps_recovery_journal(), test_guard_is_verified_before_allowing_proxy_or_tun() (+6 more)

### Community 20 - "check-kill-switch-lab.py"
Cohesion: 0.08
Nodes (28): checked_powershell(), dns_query(), expect_blocked(), guard(), guest(), peer(), record(), tcp() (+20 more)

### Community 21 - "ScreenAbout"
Cohesion: 0.08
Nodes (11): test_update_dialog_falls_back_to_official_installer_on_verification_error(), test_update_dialog_prepares_helper_then_uses_normal_shutdown(), test_update_dialog_renders_markdown_and_screen_about_integration(), _LegalTextEdit, _DeltaDownloadJob, _DeltaDownloadWorker, _GitUpdateJob, UpdateDialog (+3 more)

### Community 22 - "FaviconResolver"
Cohesion: 0.05
Nodes (21): test_favicon_cache_dir_isolation_and_getattr(), test_favicon_resolver_offline(), test_favicon_resolver_privacy_rules(), test_favicon_resolver_thread_safety_signals(), test_favicon_safe_filename_windows_chars(), test_favicon_worker_ssrf_and_limits(), test_render_squircle_pixmap(), test_squircle_icon_widget() (+13 more)

### Community 23 - "main"
Cohesion: 0.07
Nodes (11): main(), parse_args(), CLIMinimizedTest, ExitCodeTest, LinuxPathTest, NoConsoleStreamTest, _run_main(), SharedFlowOrderTest (+3 more)

### Community 24 - "test_xray_configs.py"
Cohesion: 0.09
Nodes (16): _FakeServer, _qapp_available(), XrayDnsAndProtocolTest, XrayFullConfigTest, XraySSAndTrojanConfigTest, XrayStreamSettingsTest, XrayVlessConfigTest, XrayVmessConfigTest (+8 more)

### Community 25 - "killswitch_linux.py"
Cohesion: 0.14
Nodes (22): _mock_nft(), test_bootstrap_permit_does_not_allow_tunnel_proxy_or_dns(), test_endpoint_scope_and_device_allowlist(), test_invalid_endpoint_is_rejected(), test_invalid_snapshot_stops_start_without_removing_protection(), test_never_touch_foreign_or_legacy_table(), test_switch_replaces_owned_table_in_one_batch_and_cleanup_is_idempotent(), apply() (+14 more)

### Community 26 - "ScreenAbout"
Cohesion: 0.11
Nodes (4): test_screen_about_full_flow(), BlobAvatarView, _make_line_pixmap(), ScreenAbout

### Community 27 - "screen_about.py"
Cohesion: 0.13
Nodes (4): format_legal_html(), LegalDialog, load_legal_text(), ui_font()

### Community 28 - "test_killswitch_connection_v2.py"
Cohesion: 0.10
Nodes (13): FakeEngine, node(), protected(), test_direct_split_rule_rejected_after_arming(), test_guard_install_failure_prevents_process_start(), test_multihop_only_allows_physical_entry(), test_queued_error_from_previous_process_does_not_stop_replacement(), test_queued_stop_from_failed_connection_does_not_stop_replacement_probe() (+5 more)

### Community 30 - ".start"
Cohesion: 0.05
Nodes (19): test_singbox_engine_get_clash_api_info(), PdeathsigAndProcessLifecycleTest, ProxyEngineBaseTest, SingBoxEngineTunCapabilitiesTest, test_linux_engine_starts_chain_with_both_nodes(), ConnectionFlowTest, _completed(), _conflict_manager() (+11 more)

### Community 32 - "Color Picker"
Cohesion: 0.07
Nodes (4): ColorPickerDialogTest, ColorPickerDialog, _HueBar, _SVPlane

### Community 33 - "singbox_config.py"
Cohesion: 0.08
Nodes (25): _chain_config(), test_config_has_no_direct_or_single_hop_route(), test_ip_entry_needs_no_direct_dns(), test_linux_tun_chain_uses_native_redirect_without_bypass(), test_unsupported_expired_or_same_endpoint_fails_before_build(), test_wake_reconnect_keeps_both_roles(), SingBoxDnsServerTest, build_killswitch_config() (+17 more)

### Community 34 - "THP Subscription Processing"
Cohesion: 0.09
Nodes (9): test_thp_async_probe_and_queue(), test_thp_dns_cache_and_single_flight(), test_thp_sort_key_order(), fake_probe(), parse_target_endpoint(), Thp, _worker(), _on_done() (+1 more)

### Community 35 - "test_smart_search.py"
Cohesion: 0.05
Nodes (40): FakeSocket, _response(), test_parser_reads_valid_responses(), test_parser_rejects_errors_and_malformed_input(), test_parser_sets_socket_timeout(), test_parser_trims_body_to_content_length(), _make_server(), test_sort_servers_by_alphabet() (+32 more)

### Community 36 - "pytest"
Cohesion: 0.11
Nodes (22): _qapp_available(), _fake_runtime(), _make_fake_resp(), _synthetic_release(), test_bad_manifest_or_file_does_not_leave_staging(), test_confirmed_byte_ranges_are_bounded_and_reassembled(), opened(), test_download_and_stage_delta_rejects_bad_archive_sha256() (+14 more)

### Community 37 - "EngineType"
Cohesion: 0.08
Nodes (17): EngineRegistryAndLookupTest, _qapp_available(), ResolveEngineRoutingTest, fake_check(), FindUsableBackendTest, get_real_core_engine(), CheckResult, EngineType (+9 more)

### Community 38 - "Test Workflow"
Cohesion: 0.06
Nodes (37): concurrency, cancel-in-progress, group, QT_QPA_PLATFORM, jobs, lint, test, permissions (+29 more)

### Community 39 - "Server Row Rendering"
Cohesion: 0.16
Nodes (3): test_settings_and_server_item_ping_display_modes(), test_lazy_timer_and_animation_allocation(), ServerItem

### Community 41 - "test_routing.py"
Cohesion: 0.06
Nodes (54): test_create_and_clone_routing_profile(), test_delete_routing_profile(), test_export_and_import_all_profiles_bundle(), test_export_and_import_single_profile(), test_get_profile_rules(), test_list_and_get_active_profiles(), test_rename_routing_profile(), test_save_and_load_routing_rules_active_profile_sync() (+46 more)

### Community 42 - "test_singbox_configs.py"
Cohesion: 0.06
Nodes (27): _qapp_available(), TestSingBoxHysteria2Config, _qapp_available(), SingBoxTransportTest, SingBoxTrojanConfigTest, SingBoxTuicConfigTest, SingBoxVlessConfigTest, SingBoxVmessConfigTest (+19 more)

### Community 43 - "Release Workflow"
Cohesion: 0.07
Nodes (31): name, runs-on, steps, name, runs-on, steps, jobs, build-linux (+23 more)

### Community 45 - "_generate_config"
Cohesion: 0.12
Nodes (8): _FakeServer, SingBoxPortsConfigTest, SingBoxSelectorActiveServerTest, SingBoxSSConfigTest, SingBoxTunConfigTest, SingBoxTunnelOptionsTest, _generate_config(), set_debug_logs()

### Community 46 - "twinsock.py"
Cohesion: 0.08
Nodes (28): _ss_link(), test_add_server_dialog_hints_tws3(), test_save_settings_is_atomic_and_handles_oserror(), test_share_key_generation_and_persistence(), test_share_token_edge_cases_and_tampering(), test_share_token_roundtrips_and_bundles(), test_vault_sealing_properties(), test_vault_tamper_and_legacy_handling() (+20 more)

### Community 47 - ".apply_theme"
Cohesion: 0.10
Nodes (5): test_settings_screen_card_routing_theme(), test_settings_screen_routing_section(), test_settings_screen_sort_combo(), HubRow, _style_beta_badge()

### Community 48 - "test_notifications.py"
Cohesion: 0.18
Nodes (6): _qapp_available(), test_notification_manager_all_types_enabled(), test_notification_manager_individual_toggles(), test_notification_manager_master_disabled(), NotificationManager, NotificationType

### Community 49 - "VLESS Links"
Cohesion: 0.14
Nodes (15): test_generate_singbox_vless_outbounds(), test_generate_xray_vless_outbounds(), test_parse_vless_variants_and_invalid_inputs(), test_round_trip_export_and_parse(), test_to_server_and_from_server_bridge(), _default_alpn(), effective_sni(), export_vless_url() (+7 more)

### Community 51 - "test_single_instance.py"
Cohesion: 0.10
Nodes (10): SingleInstanceLockTest, test_notify_nonexistent_server_fails_cleanly(), test_server_and_client_notification(), test_setup_single_instance_server_registers_about_to_quit(), test_setup_single_instance_server_without_qapp(), acquire_single_instance_lock(), get_single_instance_name(), notify_running_instance() (+2 more)

### Community 52 - "Routing Screen Persistence"
Cohesion: 0.13
Nodes (10): test_routing_screen_view_with_profile_bar_integration(), test_migration_empty_settings(), test_migration_legacy_flat_config_to_default_profile(), test_routing_screen_empty_state_and_theme(), test_routing_screen_rule_deletion_isolated(), RoutingScreenView, ensure_routing_profiles(), get_profile_rules() (+2 more)

### Community 53 - "Clash Traffic Monitoring"
Cohesion: 0.09
Nodes (4): test_clash_traffic_monitor_handles_timeout_then_data(), test_clash_traffic_monitor_streams_and_stops(), on_traffic(), ClashTrafficMonitor

### Community 56 - "SlideContainer"
Cohesion: 0.16
Nodes (3): test_slide_container_sizing_and_transitions(), SlideContainer, _on_done()

### Community 58 - "startup_utils.py"
Cohesion: 0.08
Nodes (13): test_autostart_lifecycle_cross_platform(), test_excepthook_and_sigint_handlers(), KillSwitchStartupTest, configure_pixmap_cache(), find_usable_backend(), get_autostart_desktop_path(), initialize(), install_excepthook() (+5 more)

### Community 59 - "Native Startup Events"
Cohesion: 0.10
Nodes (7): test_platform_env_and_handlers(), test_tray_and_power_native_filters(), desktop_file_name(), LinuxDBusPowerNetworkFilter, _register_taskbar_created_message(), _subscribe_dbus_signal(), TrayAndPowerFilter

### Community 60 - "Animated Radio Buttons"
Cohesion: 0.11
Nodes (3): AnimatedRadioButton, _get_shared_fonts(), role_colors()

### Community 61 - "ScreenMain"
Cohesion: 0.17
Nodes (3): test_conditional_badge_tracks_status_without_empty_space(), test_expanding_large_middle_group_keeps_rows_in_order(), ScreenMain

### Community 62 - "TaskbarView"
Cohesion: 0.16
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

### Community 68 - "Ping List Reordering"
Cohesion: 0.14
Nodes (3): PingReorder, _Row, row_identity()

### Community 69 - "Animated Copy Button"
Cohesion: 0.07
Nodes (3): _AccentCard, _lerp_color(), _MorphCopyButton

### Community 70 - "subscription_fetch.py"
Cohesion: 0.10
Nodes (15): test_is_cross_origin(), test_resolve_public_ip_literal_and_private(), _BlockedSubscription, _create_ssl_context(), _effective_port(), _is_cross_origin(), open_safe_request(), _PinnedHTTPHandler (+7 more)

### Community 72 - "Multihop Selection"
Cohesion: 0.19
Nodes (17): item_by_key(), node(), test_alt_click_selects_and_clears_without_touching_live_connection(), test_alt_on_ping_animation_surface_does_not_dispatch_ordinary_click(), test_alt_x_clears_prepared_pair(), test_configure_shortcut_is_gone_and_status_badge_is_not_an_action(), test_connect_rechecks_both_hops_for_xray_bridge(), test_draft_dialog_does_not_offer_live_connection_swap() (+9 more)

### Community 73 - "Routing Import Dialog"
Cohesion: 0.10
Nodes (4): test_routing_import_dialog_text_and_file(), get_file_dialog_style(), prepare_file_dialog_theme(), RoutingImportDialog

### Community 74 - "main.py"
Cohesion: 0.07
Nodes (14): _apply_platform_style(), run_base_test(), _show_update_result(), test_app_version_does_not_probe_cwd(), test_apply_high_dpi_policy_saved_scale(), SingleInstanceLockTest, cleanup_stale_core_processes(), apply_app_font_smoothing() (+6 more)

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
Cohesion: 0.08
Nodes (12): _link(), test_subscription_add_remote_title_and_deduplication(), test_subscription_update_remote_title_and_custom_overrides(), test_subscription_import_drops_insecure_flag(), test_subscription_pinned_cert_does_not_disable_singbox_tls(), test_multinode_same_host_and_format_parsing(), test_subscription_fetch_and_manager_errors(), _drop_untrusted_insecure() (+4 more)

### Community 83 - "ProxyProtocol"
Cohesion: 0.13
Nodes (9): test_singbox_tun_custom_dns(), test_xray_custom_dns(), test_xray_rejects_dot_dns(), test_shortcuts_registered_on_main_window(), test_save_manual_servers_atomic(), test_save_manual_servers_failure_preserves_original(), sample_servers(), test_server_list_panel_integration() (+1 more)

### Community 84 - "ProxyProtocol"
Cohesion: 0.06
Nodes (32): TestHysteria2LinkParser, guarded_engine(), test_guard_rejects_invalid_endpoint(), test_guarded_multihop_limits_physical_dial_to_entry_and_ipv6(), test_guarded_split_routes_can_reject_but_not_go_direct(), test_guarded_start_rejects_unsupported_before_any_subprocess(), test_guarded_tun_only_dials_pinned_endpoint_and_remote_dns(), test_native_udp_transports_have_a_udp_only_physical_endpoint() (+24 more)

### Community 87 - "killswitch_app_netns.py"
Cohesion: 0.16
Nodes (13): blocked(), client(), DoH, peer(), Proxy, request(), run_app(), assert_resolved_egress() (+5 more)

### Community 89 - "ThemeSnapshotFade"
Cohesion: 0.14
Nodes (4): apply_theme_tokens(), theme_tokens(), ThemeSnapshotFade, clear_cache()

### Community 90 - "Shared Test Fixtures"
Cohesion: 0.14
Nodes (8): _disable_sub_auto_update(), _drain_qt_threadpool(), _forbid_privileged_commands(), guarded(), _isolate_app_config_dir(), main_win(), _mock_system_tray_and_elevation(), qapp()

### Community 91 - "M3Theme"
Cohesion: 0.07
Nodes (18): test_kill_switch_does_not_inherit_removed_setting(), test_settings_screen_lan_section_and_qr_dialog(), test_settings_screen_notifications_hub_and_navigation(), test_settings_screen_notifications_toggles_and_live_values(), _qapp_available(), test_appearance_scale_control_persists_value(), test_appearance_section_theme_spec_and_swatches(), test_connection_section_engine_and_dns_combos() (+10 more)

### Community 92 - ".refresh"
Cohesion: 0.14
Nodes (10): _qapp_available(), test_grouped_search_filters_each_group_once(), test_server_row_reuses_text_without_country_tiles(), test_virtual_rows_across_collapsed_headers_and_middle_expansion(), test_virtualization_ping_result_updates_when_scrolled_into_view(), test_virtualization_rebinds_only_rows_entering_the_window(), track(), test_virtualization_scrolling_updates_visible_window() (+2 more)

### Community 94 - "Desktop Features and Security"
Cohesion: 0.19
Nodes (13): MPL-2.0, Local profile data, LAN Proxy Gateway, Local SOCKS5 and HTTP proxy, Material 3, Routing profiles, Socksicle на русском, Socksicle Desktop (+5 more)

### Community 95 - "screen_about.py"
Cohesion: 0.11
Nodes (13): _release_response(), test_about_button_checks_selected_channel(), test_update_channel_urls_and_settings_combo(), _AvatarFetchJob, Contributor, _rgba_css(), _UpdateCheckJob, fetch_latest_release() (+5 more)

### Community 96 - "subscription_store.py"
Cohesion: 0.08
Nodes (26): _b64_encode(), _make_aead2022_link(), _make_legacy_link(), _make_sip002_link(), test_sip008_json_parsing_and_security(), test_ss_parser_plugins_and_decoding(), test_subscription_metadata_and_description(), _mock_resp() (+18 more)

### Community 97 - "linux_tun.py"
Cohesion: 0.15
Nodes (8): _make_getcap_output(), fake_run(), TestCapabilities, find_free_api_port(), grant_tun_capabilities(), has_tun_capabilities(), new_api_secret(), _which()

### Community 98 - "SegmentedPillBar"
Cohesion: 0.23
Nodes (3): test_segmented_pill_bar(), test_segmented_pill_bar_rapid_clicks(), SegmentedPillBar

### Community 99 - "Tray Menu Tests"
Cohesion: 0.13
Nodes (7): _menu_texts(), _walk(), _qapp_available(), test_collapse_toggle_does_not_rebuild_tray_menu(), test_subscription_update_rebuilds_tray_menu(), test_tray_connect_to_unknown_server_is_noop(), test_tray_disconnect_action_requests_disconnect()

### Community 101 - "killswitch.py"
Cohesion: 0.16
Nodes (10): answer(), test_bad_answer_does_not_trigger_plain_dns_fallback(), test_bootstrap_follows_only_matching_answer_chain(), test_malformed_and_local_names_never_leave_the_process(), _answer(), endpoint_literal(), _hostname(), _query() (+2 more)

### Community 102 - "test_tray_pause.py"
Cohesion: 0.12
Nodes (4): pause_context(), test_kill_switch_blocks_pause_and_never_touches_rules(), test_tray_pause_uses_exact_active_server_even_if_other_row_selected(), test_unavailable_target_cancels_pause_without_changing_servers()

### Community 103 - "grant_tun_capabilities"
Cohesion: 0.07
Nodes (31): test_check_tun_capabilities(), test_files_match(), test_get_log_dir_is_inside_config_dir_on_linux(), test_grant_tun_capabilities_and_polkit(), test_grant_tun_capabilities_copies_from_read_only_appimage(), test_grant_tun_capabilities_syncs_from_appdir_when_passed_config_path(), test_grant_tun_capabilities_updates_when_sha256_differs_same_size(), test_grant_tun_capabilities_windows_missing_statvfs() (+23 more)

### Community 105 - "theme.py"
Cohesion: 0.25
Nodes (6): lerp_color_hex(), lerp_theme_tokens(), _delinearize(), _linearize(), _blend_hex(), _hex_to_rgba()

### Community 106 - "test_singbox_version.py"
Cohesion: 0.23
Nodes (7): test_get_singbox_version_no_binary(), test_get_singbox_version_parses_stdout(), test_get_singbox_version_unknown_on_failure(), test_parse_singbox_version_invalid(), test_parse_singbox_version_supported_formats(), get_singbox_version(), parse_singbox_version()

### Community 107 - "ConnectionManager"
Cohesion: 0.08
Nodes (4): test_delayed_disconnect_cannot_release_new_generations_guard(), test_chain_readiness_checks_end_to_end(), _AsyncProbeJob, _WorkerJob

### Community 108 - "test_routing_profile_bar.py"
Cohesion: 0.07
Nodes (13): _qapp_available(), test_routing_export_dialog_save_and_copy(), test_routing_profile_bar_export_actions(), test_routing_profile_bar_import_action_invalid_json(), test_routing_profile_bar_import_action_success(), test_routing_profile_bar_initialization(), test_routing_profile_bar_new_profile_action(), test_format_routing_error() (+5 more)

### Community 111 - "theme.py"
Cohesion: 0.16
Nodes (7): _calculate_image_colorfulness(), _harmonize_hue(), _piecewise_value(), _rgb_to_lch(), _rotated_hue(), _sanitize_degrees(), _srgb_to_linear()

### Community 112 - "pathlib"
Cohesion: 0.15
Nodes (5): test_base_test_exit_status_and_no_real_startup(), test_windows_transaction_keeps_or_restores_correct_files(), wait_for(), windows_host(), restart_source_app()

### Community 114 - "Third-party Licensing"
Cohesion: 0.22
Nodes (10): GPL-3.0, Material Design Symbols, MIT License, PySide6 and Qt 6, Third-party licenses, Лицензии стороннего ПО, Acceptable use, Terms of service (+2 more)

### Community 115 - ".apply_theme"
Cohesion: 0.13
Nodes (5): _coerce_seed(), _detect_linux_wallpaper_path(), get_linux_wallpaper_accent_color(), _get_preferred_scheme_type(), _normalize_matugen_scheme_type()

### Community 116 - "test_clash_traffic.py"
Cohesion: 0.21
Nodes (7): _app(), test_format_speed_units(), test_screen_main_traffic_widget_setting_toggle(), test_screen_main_traffic_widget_visibility_and_position(), test_traffic_speed_widget_updates_and_resets(), TrafficSpeedWidget, format_speed()

### Community 117 - "show_lan_qr_dialog"
Cohesion: 0.17
Nodes (7): _build_qr_overlay_dialog(), mousePressEvent(), paintEvent(), _qr_image(), show_lan_qr_dialog(), _copy_uri(), show_server_qr_dialog()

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

### Community 123 - "sys"
Cohesion: 0.18
Nodes (3): _qapp_available(), _make_msg(), __new__()

### Community 128 - "test_ping.py"
Cohesion: 0.11
Nodes (15): _auto_cleanup_ping_servers(), _Socks5TestServer, test_async_ping_jobs_and_batch(), test_async_ping_server_job_silent_socks_bounded_by_single_timeout(), test_http_probe_status_line_validation(), test_parse_ping_url_rejects_invalid_input(), test_parse_ping_url_variants(), test_ping_http_responses_and_failures() (+7 more)

### Community 130 - ".from_link"
Cohesion: 0.24
Nodes (9): test_anytls_link_parsing_roundtrip_and_singbox_outbound(), test_config_tag_badge_for_socks_and_http(), test_parse_http_and_https_variants(), test_parse_socks_variants(), test_singbox_outbound_generation_for_socks_and_http(), test_ssh_link_parsing_roundtrip_and_singbox_outbound(), test_xray_outbound_generation_for_socks_and_http(), build_badge_texts() (+1 more)

### Community 131 - "hct.py"
Cohesion: 0.36
Nodes (7): _default_viewing_conditions(), hct_to_rgb(), _lstar_from_y(), _matmul(), _ViewingConditions, _xyz_from_jch(), _y_from_lstar()

### Community 132 - "Privacy and Subscriptions"
Cohesion: 0.29
Nodes (7): External subscription updates, Local installation ID, Network traffic no-logs policy, Privacy policy, Voluntary diagnostic sharing, Политика конфиденциальности, Independent subscription providers

### Community 133 - "Windows OTA Updates"
Cohesion: 0.29
Nodes (4): Update rollback, utils.ota_bundle, Windows modular OTA, GitHub Releases

### Community 134 - "test_main_window_tun.py"
Cohesion: 0.07
Nodes (11): _click_event(), test_connecting_animation_and_status(), test_connection_dispatch_and_threading_contract(), test_engine_setting_selection_and_transitions(), test_opening_search_keeps_main_page_scroll(), test_platform_elevation_and_killswitch_rules(), test_quit_app_hides_ui_immediately_and_cleans_up_off_thread(), test_tun_linux_grant_capabilities_success_and_failure() (+3 more)

### Community 135 - "write_config"
Cohesion: 0.24
Nodes (3): TestDaemon, TestWriteConfig, write_config()

### Community 137 - "About Screen Preview"
Cohesion: 0.33
Nodes (6): About information tab, Device and core versions, Socksicle About screen, Support logs, TwinSock key for tws3 links, Purple Socksicle emblem

### Community 138 - "Settings Screen Preview"
Cohesion: 0.33
Nodes (6): Settings gear tab, Appearance and notifications, Connection and routing, Ping and subscription settings, Socksicle settings screen, Tunnel and LAN proxy

### Community 139 - "test_twinsock.py"
Cohesion: 0.17
Nodes (5): test_export_import_and_file_safety(), test_subscription_and_secret_fields_sealing(), ServerManager, export_payload(), import_payload()

### Community 140 - "read_portal_setting"
Cohesion: 0.11
Nodes (7): M3ThemeTest, XDGPortalThemeTest, get_portal_accent_color(), get_portal_color_scheme(), _parse_portal_accent_color(), read_portal_setting(), _unwrap_dbus_variant()

### Community 141 - "killswitch_linux_netns.py"
Cohesion: 0.28
Nodes (7): assert_echo(), assert_traffic(), assert_tunnel_process_loss(), peer(), run_client(), udp_socket(), endpoint()

### Community 142 - "test_theme.py"
Cohesion: 0.17
Nodes (11): test_amoled_palette_is_pure_monochrome(), test_custom_seed_resolution(), test_dislike_analyzer(), test_dominant_color_extraction(), test_hct_blue_seed_keeps_its_hue_in_palette(), test_hct_matches_material_reference(), test_hct_to_rgb_gamut_and_round_trip(), test_yellow_and_gold_seed_preserves_chroma() (+3 more)

### Community 143 - "SingBoxDaemon"
Cohesion: 0.14
Nodes (3): _checked_port(), LinuxTunError, SingBoxDaemon

### Community 145 - "show_backend_missing"
Cohesion: 0.17
Nodes (6): test_is_singbox_version_supported(), FailureDialogTest, is_singbox_version_supported(), manual_install_instructions(), show_backend_missing(), show_singbox_outdated()

### Community 147 - "Wintun Permissions"
Cohesion: 0.40
Nodes (5): Wintun License, TUN permissions, Linux Polkit authorization, System-wide TUN, Wintun

### Community 148 - "build_config"
Cohesion: 0.36
Nodes (3): TestBuildConfig, build_config(), local_rule_sets()

### Community 149 - "download_archive"
Cohesion: 0.36
Nodes (7): _copy_body(), download_archive(), advance(), content_length(), fetch(), opened(), sequential()

### Community 151 - "test_subscription_multinode.py"
Cohesion: 0.06
Nodes (14): _capture_req_urlopen(), _finish_subscription_batch(), _header(), _refusing_open(), mock_open(), _stub_public_dns(), test_http_client_exceptions_handled_gracefully(), test_installation_id_and_hwid_headers() (+6 more)

### Community 157 - "_SafeRedirectHandler"
Cohesion: 0.06
Nodes (20): _sized_resp(), test_continue_imports_explicit_lan_subscription_once(), proceed(), respond(), test_http_consent_does_not_authorize_lan_dns_or_link_local(), test_http_consent_still_blocks_nonpublic_hosts(), test_http_import_requires_one_time_consent(), respond() (+12 more)

### Community 208 - "_StartOkEngine"
Cohesion: 0.13
Nodes (7): main_win(), _qapp_available(), _StartOkEngine, test_killswitch_probe_verifies_off_gui_thread(), main_win(), main_win(), _reset()

### Community 209 - ".refresh_data"
Cohesion: 0.28
Nodes (4): test_system_info_and_device_name_retrieval(), get_real_hwid(), get_real_os_version(), get_real_device_name()

### Community 211 - "multihop_colors.py"
Cohesion: 0.32
Nodes (4): _exit_palette(), _hct(), tone(), _palette_tone()

### Community 221 - "_RawListener"
Cohesion: 0.16
Nodes (7): _RawListener, test_async_direct_http_ping_headers_and_failure(), _run(), test_async_direct_pings(), async_direct_http_ping(), async_direct_tcp_ping(), _run_probe()

### Community 226 - "singbox_engine.py"
Cohesion: 0.06
Nodes (21): CheckLocalPortTest, EngineBinaryDiscoveryAndUsabilityTest, EngineTypeTest, _magic_for_this_platform(), _make_file(), _qapp_available(), check_local_port(), _binary_name() (+13 more)

## Knowledge Gaps
- **90 isolated node(s):** `ipv4`, `ipv6`, `v6`, `value`, `handle` (+85 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1598 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **105 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tr()` connect `set_language` to `test_lan_proxy.py`, `ConnectionManager`, `pyside6_qtcore`, `GroupHeaderCard`, `Proxy Link Parsing`, `message_box.py`, `test_proc_guard.py`, `Settings and Server Sorting`, `os`, `MessageBox`, `AddRoutingRuleDialog`, `RoundedWindow`, `EditSubscriptionDialog`, `KillSwitchManager`, `ScreenAbout`, `FaviconResolver`, `test_xray_configs.py`, `ScreenAbout`, `screen_about.py`, `test_killswitch_connection_v2.py`, `Proxy Engine Lifecycle`, `.start`, `Tray and Overlay Widgets`, `Color Picker`, `singbox_config.py`, `pytest`, `EngineType`, `Server Row Rendering`, `test_routing.py`, `Slot`, `_generate_config`, `.apply_theme`, `test_notifications.py`, `Floating Taskbar`, `Routing Screen Persistence`, `Server Import Dialog`, `startup_utils.py`, `Animated Radio Buttons`, `ScreenMain`, `subscription_fetch.py`, `Multihop Selection`, `Routing Import Dialog`, `main.py`, `TunToggleBar`, `Profile Name Dialog`, `SubscriptionManager`, `ProxyProtocol`, `ProxyProtocol`, `Telemetry Card`, `Server Filter Tabs`, `M3Theme`, `Connection Logs`, `screen_about.py`, `subscription_store.py`, `killswitch.py`, `grant_tun_capabilities`, `ConnectionManager`, `test_routing_profile_bar.py`, `CardActiveServer`, `show_lan_qr_dialog`, `ChevronView`, `ServerListPanel`, `ThemeSwatchButton`, `.from_link`, `test_main_window_tun.py`, `test_twinsock.py`, `show_backend_missing`, `test_subscription_multinode.py`, `test_subscription_ui_and_management_flow`, `_SafeRedirectHandler`, `_StartOkEngine`, `humanize_error`, `singbox_engine.py`?**
  _High betweenness centrality (0.187) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `M3Theme` (e.g. with `ColorPickerDialogTest` and `M3ThemeTest`) actually correct?**
  _`M3Theme` has 11 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ipv4`, `ipv6`, `v6` to the rest of the system?**
  _90 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `kill_switch.cpp` be split into smaller, more focused modules?**
  _Cohesion score 0.06196291270918137 - nodes in this community are weakly interconnected._
- **Why does `M3Theme` connect `M3Theme` to `test_lan_proxy.py`, `ping.py`, `pyside6_qtcore`, `set_language`, `message_box.py`, `MessageBox`, `AddRoutingRuleDialog`, `RoundedWindow`, `ScreenAbout`, `main`, `ScreenAbout`, `Tray and Overlay Widgets`, `Color Picker`, `singbox_config.py`, `test_smart_search.py`, `pytest`, `Server Row Rendering`, `test_routing.py`, `twinsock.py`, `.apply_theme`, `test_notifications.py`, `Routing Screen Persistence`, `Server Import Dialog`, `Experimental Power Button`, `ScreenMain`, `TaskbarView`, `Routing List Virtualization`, `Multihop Selection`, `Routing Import Dialog`, `main.py`, `TunToggleBar`, `Ping Animation Tests`, `Profile Name Dialog`, `Shared Test Fixtures`, `.refresh`, `screen_about.py`, `SegmentedPillBar`, `grant_tun_capabilities`, `theme.py`, `test_routing_profile_bar.py`, `theme.py`, `.apply_theme`, `test_clash_traffic.py`, `ThemeSwatchButton`, `read_portal_setting`, `test_theme.py`, `test_subscription_ui_and_management_flow`, `app_icon`, `.__init__`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `Server` (e.g. with `TestHysteria2LinkParser` and `TestSingBoxHysteria2Config`) actually correct?**
  _`Server` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `start_linux_death_guard` be split into smaller, more focused modules?**
  _Cohesion score 0.13 - nodes in this community are weakly interconnected._