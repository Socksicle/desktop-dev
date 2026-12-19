# Graph Report - Socksicle  (2026-12-19)

## Corpus Check
- 263 files · ~193,069 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 2, .graphify-bak 1, .policy 1)

## Summary
- 4394 nodes · 11493 edges · 207 communities (106 shown, 101 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 1111 edges (avg confidence: 0.88)
- Token cost unavailable. Graphify recorded 0 input and 0 output because worker usage was unavailable.
- Raw extraction flagged 1,011 dangling edges and 5 self-loops. Repeated endpoint pairs collapse 1,303 edges in undirected mode (1,300 in directed mode). All exported endpoints resolve.
- No AST symbols for `pyproject.toml`, `utils/engines/__init__.py`, or `utils/i18n_en.py`.

## Community Hubs (Navigation)
- Server Models and Bridges
- Linux Process Lifecycle
- Subscription Fetch and Storage
- Connection Manager Settings
- Sing-box Engine Configuration
- Network Latency Probes
- Animation and Stylesheets
- Startup and Localization
- Active Server Cards
- Proxy Link Parsing
- Window and QR Overlays
- Geographic Server Filtering
- Settings and Server Sorting
- Process Guard Cleanup
- Platform Privilege Checks
- Message Dialogs
- Routing Rule Editor
- Main Window Dashboard
- Material Color Generation
- Network Kill Switch
- Virtual Server Lists
- Application Updater
- Routing Rule Icons
- Application Entry Points
- Xray Engine Configuration
- TUN Connection Handling
- Update Dialog
- Legal Notices
- Routing Profile Management
- Proxy Engine Lifecycle
- Settings Theme Transitions
- Tray and Overlay Widgets
- Color Picker
- Sing-box Multihop Chains
- THP Subscription Processing
- Subscription Editor
- OTA Manifest Verification
- Engine Selection
- Test Workflow
- Server Row Rendering
- Header TUN Controls
- Single Instance Locking
- Sing-box Outbound Transports
- Release Workflow
- Routing Profile Controls
- Routing Rule Serialization
- TwinSock Cryptography
- Multihop Theme Colors
- Desktop Notifications
- VLESS Links
- Floating Taskbar
- Routing Application Icons
- Routing Screen Persistence
- Clash Traffic Monitoring
- Floating Action Buttons
- Server Import Dialog
- Settings Scroll Behavior
- Experimental Power Button
- LAN Proxy Settings
- Native Startup Events
- Animated Radio Buttons
- Dashboard Traffic and Multihop
- Routing Export Dialog
- Linux Installer
- Routing List Virtualization
- Dependabot Configuration
- Main Power Button
- Configuration Tag Badges
- Ping List Reordering
- Animated Copy Button
- Subscription Server Selection
- Keyboard Navigation
- Multihop Selection
- Routing Import Dialog
- Traffic Speed Display
- Toggle Switch Motion
- Tray Pause Tests
- Virtual Server Groups
- Engine Binary Discovery
- Ping Animation Tests
- Profile Name Dialog
- Windows Job Objects
- Subscription Management
- Subscription Progress Indicator
- TwinSock Profile Tests
- Telemetry Card
- Material Scroll Area
- Settings Option Cards
- Server Filter Tabs
- Theme Palette Transitions
- Shared Test Fixtures
- Sing-box Version Checks
- Theme Specifications
- Connection Logs
- Desktop Features and Security
- Message Types
- Autostart Lifecycle
- Subscription Failure Tests
- Windows Accent Colors
- Tray Menu Tests
- Circular Avatar Cache
- Animated Screen Stack
- Profile Bar Tests
- Startup Signal Handling
- OTA File Transfers
- Linux TUN Capabilities
- Subscription Refresh Tests
- Animated Avatar
- Settings Combo Box
- Power Button Interactions
- Connection Animation Tests
- Settings Persistence
- Scrollbar Overlay
- Linux Clash Control
- Third-party Licensing
- Linux TUN Daemon
- Connection Thread Dispatch
- Ping Reorder Motion
- Clipboard Shortcut Tests
- Subscription Redirect Headers
- Desktop Engineering Guidelines
- Dashboard Screenshot
- Batch Ping Options
- Server Group Reveal
- Classic Motion Tests
- Linux TUN Configuration
- Pinned Subscription Connections
- About Accent Card
- About Line Artwork
- Theme Color Swatches
- Installed Application Discovery
- Sing-box Process Ownership
- Privacy and Subscriptions
- Windows OTA Updates
- Linux Port Validation
- TUN Conflict Recovery
- Hardware ID Field
- About Screen Preview
- Settings Screen Preview
- Legal Text Viewer
- Traffic Monitor Errors
- Connection Test Fixtures
- TCP Test Listener
- SOCKS5 Rate Limiting
- Startup Process Doubles
- Traffic Direction Arrows
- QUIC Ping Protocol
- Wintun Permissions
- Server Dialog Tests
- Subscription Refresh Shortcut
- Connection Toggle Shortcut
- Subscription Batch Completion
- Avatar Fetching
- Kill Switch Timing
- TUN Control API
- Settings Card Spacing
- Subscription DNS Fixtures
- Switch Color Interpolation
- TwinSock Profile Export
- User-facing Errors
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

## God Nodes (most connected - your core abstractions)
1. `tr()` - 287 edges
2. `M3Theme` - 162 edges
3. `Server` - 141 edges
4. `RoundedWindow` - 140 edges
5. `ProxyProtocol` - 108 edges
6. `SettingsScreen` - 107 edges
7. `ConnectionManager` - 93 edges
8. `MessageBox` - 90 edges
9. `SingBoxEngine` - 68 edges
10. `ServerListPanel` - 67 edges

## Surprising Connections (you probably didn't know these)
- `_show_update_result()` --uses--> `MessageBox`  [INFERRED]
  main.py → ui/message_box.py
- `_mock_system_tray_and_elevation()` --uses--> `M3Theme`  [INFERRED]
  tests/conftest.py → utils/theme.py
- `_disable_sub_auto_update()` --uses--> `SubscriptionManager`  [INFERRED]
  tests/conftest.py → utils/subscription_manager.py
- `ConnectionManagerInitTest` --uses--> `EngineType`  [INFERRED]
  tests/test_connection_manager.py → utils/engines/base.py
- `ConnectionManagerSwitchEngineTest` --uses--> `EngineType`  [INFERRED]
  tests/test_connection_manager.py → utils/engines/base.py

## Import Cycles
- 2-file cycle: `utils/routing_profiles.py -> utils/routing_rules.py -> utils/routing_profiles.py`

## Communities (207 total, 101 thin omitted)

### Community 0 - "Server Models and Bridges"
Cohesion: 0.04
Nodes (55): main_win(), test_singbox_tun_custom_dns(), test_xray_custom_dns(), test_xray_rejects_dot_dns(), _qapp_available(), TestHysteria2LinkParser, TestSingBoxHysteria2Config, _sample_server() (+47 more)

### Community 1 - "Linux Process Lifecycle"
Cohesion: 0.04
Nodes (29): CheckLocalPortTest, _qapp_available(), LinuxDeathGuardTest, launcher(), _qapp_available(), TestPreMatchRules, test_connecting_animation_and_status(), test_engine_setting_selection_and_transitions() (+21 more)

### Community 2 - "Subscription Fetch and Storage"
Cohesion: 0.03
Nodes (44): test_lan_ip_discovery_filters_loopback_linklocal_and_tun(), test_subscription_metadata_and_description(), _mock_resp(), _sized_resp(), test_is_cross_origin(), test_read_limited_body_chunked(), test_read_limited_body_slowloris_timeout(), test_refuse_logs_host_not_token() (+36 more)

### Community 3 - "Connection Manager Settings"
Cohesion: 0.05
Nodes (25): ConnectionManagerApplySettingsTest, ConnectionManagerDisconnectTest, ConnectionManagerInitTest, ConnectionManagerPingTest, ConnectionManagerProbeTest, ConnectionManagerSwitchEngineTest, ConnectionManagerToggleSerializationTest, ConnectionManagerToggleTest (+17 more)

### Community 4 - "Sing-box Engine Configuration"
Cohesion: 0.04
Nodes (21): test_singbox_engine_get_clash_api_info(), PdeathsigAndProcessLifecycleTest, ProxyEngineBaseTest, SecureConfigFileTest, SingBoxEngineTunCapabilitiesTest, _FakeServer, SingBoxPortsConfigTest, SingBoxSelectorActiveServerTest (+13 more)

### Community 5 - "Network Latency Probes"
Cohesion: 0.05
Nodes (44): _auto_cleanup_ping_servers(), _Socks5TestServer, test_async_direct_http_ping_headers_and_failure(), _run(), test_async_direct_pings(), test_async_hysteria2_falls_back_to_tcp_when_quic_fails(), _run(), test_async_ping_all_checks_proxy_ready_once_per_batch() (+36 more)

### Community 6 - "Animation and Stylesheets"
Cohesion: 0.07
Nodes (8): test_shortcuts_registered_on_main_window(), fluid_easing(), motion_enabled(), spatial_easing(), _security_label(), build_app_stylesheet(), set_role(), set_button_icon()

### Community 7 - "Startup and Localization"
Cohesion: 0.04
Nodes (33): _format_signature(), _restore_language(), test_i18n_catalogs_integrity(), test_live_language_switch_retranslates_open_settings_and_navigation(), test_lookup_fallbacks_and_plural_rules(), _used_tr_keys(), test_expiry_display_distinguishes_unlimited_expired_and_partial_days(), test_apply_high_dpi_policy_saved_scale() (+25 more)

### Community 8 - "Active Server Cards"
Cohesion: 0.04
Nodes (8): CardActiveServer, _SmoothTile, ChevronView, ElidedLabel, GroupHeaderCard, _solid_icon(), RoutingSectionHeader, create_or_update_group_card()

### Community 9 - "Proxy Link Parsing"
Cohesion: 0.05
Nodes (38): _b64_encode(), _b64_encode_json(), TestFromLinkBackwardCompat, TestOptimizations, TestParseHysteria2Link, TestParseTrojanLink, TestParseTuicLink, TestParseVlessLink (+30 more)

### Community 10 - "Window and QR Overlays"
Cohesion: 0.05
Nodes (32): test_apply_hyprland_window_rules(), test_configure_main_window_floating(), test_configure_main_window_tiling(), test_default_window_size_scales_for_desktop_and_compact(), test_floating_desktops(), test_get_resize_edge(), test_override_env(), test_save_and_restore_window_geometry() (+24 more)

### Community 11 - "Geographic Server Filtering"
Cohesion: 0.05
Nodes (41): FakeSocket, _response(), test_parser_reads_valid_responses(), test_parser_rejects_errors_and_malformed_input(), test_parser_sets_socket_timeout(), test_parser_trims_body_to_content_length(), _make_server(), test_sort_servers_by_alphabet() (+33 more)

### Community 12 - "Settings and Server Sorting"
Cohesion: 0.06
Nodes (3): test_settings_screen_card_routing_theme(), test_settings_screen_sort_combo(), SettingsScreen

### Community 13 - "Process Guard Cleanup"
Cohesion: 0.05
Nodes (30): CleanupTest, FreePortTest, importlib_rmtree(), MarkerTest, ProcessLivenessPlatformTest, _sleep_proc(), test_wait_for_tun_adapter_gone_scenarios(), cleanup_stale_engines() (+22 more)

### Community 14 - "Platform Privilege Checks"
Cohesion: 0.06
Nodes (34): test_check_tun_capabilities(), test_files_match(), test_get_log_dir_is_inside_config_dir_on_linux(), test_grant_tun_capabilities_and_polkit(), test_grant_tun_capabilities_copies_from_read_only_appimage(), test_grant_tun_capabilities_syncs_from_appdir_when_passed_config_path(), test_grant_tun_capabilities_updates_when_sha256_differs_same_size(), test_grant_tun_capabilities_windows_missing_statvfs() (+26 more)

### Community 15 - "Message Dialogs"
Cohesion: 0.06
Nodes (6): MessageBox, apply_button_style(), BadgeWidget, ButtonRole, _parse_badge_color(), StandardButton

### Community 16 - "Routing Rule Editor"
Cohesion: 0.06
Nodes (9): test_add_routing_rule_dialog(), test_segmented_pill_bar(), test_segmented_pill_bar_rapid_clicks(), test_slide_container_sizing_and_transitions(), AddRoutingRuleDialog, _create_input(), SegmentedPillBar, SlideContainer (+1 more)

### Community 17 - "Main Window Dashboard"
Cohesion: 0.05
Nodes (9): test_dashboard_has_no_summary_or_ip_even_with_saved_card_options(), test_experiment_gate_does_not_replace_saved_window_geometry(), _click_event(), test_header_tun_badge_lifecycle_and_sync(), test_sub_update_failed_modal_suppression(), test_main_window_server_sort_and_ping_finished(), test_window_show_and_activate(), main_win() (+1 more)

### Community 18 - "Material Color Generation"
Cohesion: 0.06
Nodes (26): M3ThemeTest, test_amoled_palette_is_pure_monochrome(), test_dislike_analyzer(), test_dominant_color_extraction(), test_hct_blue_seed_keeps_its_hue_in_palette(), test_hct_matches_material_reference(), test_hct_to_rgb_gamut_and_round_trip(), test_yellow_and_gold_seed_preserves_chroma() (+18 more)

### Community 19 - "Network Kill Switch"
Cohesion: 0.07
Nodes (14): _NetshResult, test_clean_stale_linux_without_root_warns(), test_clean_stale_windows_without_admin(), test_killswitch_basics_and_admin_check(), test_killswitch_cleanup_and_encoding_safety(), test_killswitch_linux_nftables_lifecycle_and_rollback(), test_killswitch_windows_failure_safeties(), test_killswitch_windows_lifecycle_and_multinode() (+6 more)

### Community 20 - "Virtual Server Lists"
Cohesion: 0.07
Nodes (11): _qapp_available(), test_grouped_search_filters_each_group_once(), test_server_row_reuses_text_without_country_tiles(), test_shared_fonts_across_animated_radio_buttons(), test_virtualization_ping_result_updates_when_scrolled_into_view(), test_virtualization_rebinds_only_rows_entering_the_window(), track(), test_virtualization_scrolling_updates_visible_window() (+3 more)

### Community 21 - "Application Updater"
Cohesion: 0.07
Nodes (35): _fake_runtime(), _make_fake_resp(), _synthetic_release(), test_bad_manifest_or_file_does_not_leave_staging(), test_confirmed_byte_ranges_are_bounded_and_reassembled(), opened(), test_download_and_stage_delta_rejects_bad_archive_sha256(), test_download_and_stage_delta_stages_verified_files_without_installing() (+27 more)

### Community 22 - "Routing Rule Icons"
Cohesion: 0.06
Nodes (24): _qapp_available(), test_add_routing_rule_dialog_action_bar(), test_build_singbox_rules(), test_build_xray_rules(), test_clean_rule_value(), test_clean_rule_value_query_and_fragment(), test_favicon_cache_dir_isolation_and_getattr(), test_favicon_resolver_offline() (+16 more)

### Community 23 - "Application Entry Points"
Cohesion: 0.05
Nodes (18): _apply_platform_style(), main(), parse_args(), run_base_test(), _show_update_result(), CLIMinimizedTest, ExitCodeTest, LinuxPathTest (+10 more)

### Community 24 - "Xray Engine Configuration"
Cohesion: 0.06
Nodes (21): EngineMetadataAndTargetTest, EngineIntegrationTest, _free_port(), _FakeServer, _qapp_available(), XrayDnsAndProtocolTest, XrayEngineClassTest, XrayFullConfigTest (+13 more)

### Community 25 - "TUN Connection Handling"
Cohesion: 0.12
Nodes (4): test_platform_elevation_and_killswitch_rules(), test_tun_linux_grant_capabilities_success_and_failure(), _PauseRequest, server_identity()

### Community 26 - "Update Dialog"
Cohesion: 0.07
Nodes (13): test_app_version_does_not_probe_cwd(), test_screen_about_full_flow(), test_update_dialog_falls_back_to_official_installer_on_verification_error(), test_update_dialog_prepares_helper_then_uses_normal_shutdown(), test_update_dialog_renders_markdown_and_screen_about_integration(), ScreenAbout, _DeltaDownloadJob, _DeltaDownloadWorker (+5 more)

### Community 27 - "Legal Notices"
Cohesion: 0.07
Nodes (14): _release_response(), test_about_button_checks_selected_channel(), test_system_info_and_device_name_retrieval(), format_legal_html(), LegalDialog, load_legal_text(), apply_m3_scrollbar(), get_m3_scrollbar_stylesheet() (+6 more)

### Community 28 - "Routing Profile Management"
Cohesion: 0.12
Nodes (23): test_delete_routing_profile(), test_export_and_import_all_profiles_bundle(), test_export_and_import_single_profile(), test_list_and_get_active_profiles(), test_migration_empty_settings(), test_migration_legacy_flat_config_to_default_profile(), test_rename_routing_profile(), test_switch_routing_profile() (+15 more)

### Community 29 - "Proxy Engine Lifecycle"
Cohesion: 0.06
Nodes (3): humanize_error(), ProxyEngine, _reserve_port()

### Community 30 - "Settings Theme Transitions"
Cohesion: 0.07
Nodes (21): test_settings_screen_lan_section_and_qr_dialog(), test_settings_screen_notifications_hub_and_navigation(), test_settings_screen_notifications_toggles_and_live_values(), test_routing_screen_dynamic_live_height_updates(), test_settings_screen_routing_section(), _qapp_available(), test_appearance_scale_control_persists_value(), test_appearance_section_theme_spec_and_swatches() (+13 more)

### Community 32 - "Color Picker"
Cohesion: 0.07
Nodes (4): ColorPickerDialogTest, ColorPickerDialog, _HueBar, _SVPlane

### Community 33 - "Sing-box Multihop Chains"
Cohesion: 0.08
Nodes (20): _chain_config(), pair(), test_config_has_no_direct_or_single_hop_route(), test_ip_entry_needs_no_direct_dns(), test_unsupported_expired_or_same_endpoint_fails_before_build(), test_wake_reconnect_keeps_both_roles(), SingBoxDnsServerTest, _apply_tunnel_options() (+12 more)

### Community 34 - "THP Subscription Processing"
Cohesion: 0.09
Nodes (10): test_thp_dns_cache_and_single_flight(), test_thp_dns_timeout_does_not_poison_cache(), test_thp_probe_sync_scenarios(), test_thp_sort_key_order(), fake_probe(), parse_target_endpoint(), Thp, _worker() (+2 more)

### Community 35 - "Subscription Editor"
Cohesion: 0.07
Nodes (7): EditSubscriptionDialog, _toggle_desc(), app_icon(), icon(), resolve_group_icon(), set_label_icon(), _tint_app_icon_svg()

### Community 36 - "OTA Manifest Verification"
Cohesion: 0.13
Nodes (18): build_bundle(), main(), exact_version(), module_files(), parse_manifest(), runtime_id(), safe_child(), sha256_file() (+10 more)

### Community 37 - "Engine Selection"
Cohesion: 0.09
Nodes (16): EngineRegistryAndLookupTest, _qapp_available(), ResolveEngineRoutingTest, fake_check(), EngineTypeTest, CheckResult, EngineType, check_engine() (+8 more)

### Community 38 - "Test Workflow"
Cohesion: 0.06
Nodes (37): concurrency, cancel-in-progress, group, QT_QPA_PLATFORM, jobs, lint, test, permissions (+29 more)

### Community 39 - "Server Row Rendering"
Cohesion: 0.10
Nodes (4): test_lazy_timer_and_animation_allocation(), ServerItem, WidgetPool, SignalBarsView

### Community 40 - "Header TUN Controls"
Cohesion: 0.08
Nodes (5): main_win(), _qapp_available(), test_header_buttons_emit(), HeaderBar, TunToggleBar

### Community 41 - "Single Instance Locking"
Cohesion: 0.10
Nodes (10): SingleInstanceLockTest, test_notify_nonexistent_server_fails_cleanly(), test_server_and_client_notification(), test_setup_single_instance_server_registers_about_to_quit(), test_setup_single_instance_server_without_qapp(), acquire_single_instance_lock(), get_single_instance_name(), notify_running_instance() (+2 more)

### Community 42 - "Sing-box Outbound Transports"
Cohesion: 0.11
Nodes (20): SingBoxTransportTest, _build_singbox_anytls_outbound(), _build_singbox_http_outbound(), _build_singbox_hysteria2_outbound(), _build_singbox_ss_outbound(), _build_singbox_transport(), _build_singbox_trojan_outbound(), _build_singbox_tuic_outbound() (+12 more)

### Community 43 - "Release Workflow"
Cohesion: 0.07
Nodes (31): name, runs-on, steps, name, runs-on, steps, jobs, build-linux (+23 more)

### Community 44 - "Routing Profile Controls"
Cohesion: 0.12
Nodes (6): test_routing_profile_bar_import_action_invalid_json(), test_routing_profile_bar_initialization(), test_routing_profile_bar_new_profile_action(), test_format_routing_error(), RoutingProfileBar, format_routing_error()

### Community 45 - "Routing Rule Serialization"
Cohesion: 0.12
Nodes (15): test_export_routing_payload(), test_export_routing_rules_file(), test_import_routing_corrupt_json(), test_import_routing_invalid_data_types(), test_import_routing_missing_required_fields(), test_import_routing_rules_roundtrip(), import_profile_payload(), sync_all_routing_rules() (+7 more)

### Community 46 - "TwinSock Cryptography"
Cohesion: 0.12
Nodes (19): test_vault_sealing_properties(), test_vault_tamper_and_legacy_handling(), _seal_subscription(), _b64url(), _b64url_decode(), decrypt_field(), decrypt_share_payload(), _derive_key_v3() (+11 more)

### Community 47 - "Multihop Theme Colors"
Cohesion: 0.10
Nodes (13): is_multihop_gesture(), _exit_palette(), _hct(), role_colors(), apply_theme_tokens(), lerp_color_hex(), lerp_theme_tokens(), theme_tokens() (+5 more)

### Community 48 - "Desktop Notifications"
Cohesion: 0.16
Nodes (7): _qapp_available(), test_notification_manager_all_types_enabled(), test_notification_manager_individual_toggles(), test_notification_manager_master_disabled(), test_ctrl_r_when_no_subscriptions(), NotificationManager, NotificationType

### Community 49 - "VLESS Links"
Cohesion: 0.14
Nodes (15): test_generate_singbox_vless_outbounds(), test_generate_xray_vless_outbounds(), test_parse_vless_variants_and_invalid_inputs(), test_round_trip_export_and_parse(), test_to_server_and_from_server_bridge(), _default_alpn(), effective_sni(), export_vless_url() (+7 more)

### Community 50 - "Floating Taskbar"
Cohesion: 0.10
Nodes (4): TaskbarCapsule, pixmap(), svg_file(), _tinted_svg()

### Community 51 - "Routing Application Icons"
Cohesion: 0.12
Nodes (7): test_render_squircle_pixmap(), test_routing_rule_row_app_subtitle(), test_squircle_icon_widget(), _color_alpha(), RoutingRuleRow, render_squircle_pixmap(), SquircleIconWidget

### Community 52 - "Routing Screen Persistence"
Cohesion: 0.14
Nodes (7): test_save_and_load_routing_rules_active_profile_sync(), test_routing_screen_empty_state_and_theme(), test_routing_screen_rule_deletion_isolated(), RoutingScreenView, get_profile_rules(), save_section_rules(), load_routing_rules()

### Community 53 - "Clash Traffic Monitoring"
Cohesion: 0.09
Nodes (4): test_clash_traffic_monitor_handles_timeout_then_data(), test_clash_traffic_monitor_streams_and_stops(), on_traffic(), ClashTrafficMonitor

### Community 54 - "Floating Action Buttons"
Cohesion: 0.09
Nodes (4): FloatingAddButton, FloatingButton, FloatingSearchButton, _mix()

### Community 58 - "LAN Proxy Settings"
Cohesion: 0.09
Nodes (7): test_build_socks5_uri_and_password_generation(), test_lan_ip_discovery_prefers_default_route_ip(), HubRow, _style_beta_badge(), build_socks5_uri(), generate_lan_password(), get_primary_lan_ip()

### Community 59 - "Native Startup Events"
Cohesion: 0.12
Nodes (6): _make_msg(), __new__(), test_tray_and_power_native_filters(), LinuxDBusPowerNetworkFilter, _subscribe_dbus_signal(), TrayAndPowerFilter

### Community 61 - "Dashboard Traffic and Multihop"
Cohesion: 0.18
Nodes (3): test_screen_main_traffic_widget_setting_toggle(), test_conditional_badge_tracks_status_without_empty_space(), ScreenMain

### Community 62 - "Routing Export Dialog"
Cohesion: 0.12
Nodes (4): test_routing_export_dialog_save_and_copy(), get_file_dialog_style(), prepare_file_dialog_theme(), RoutingExportDialog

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

### Community 70 - "Subscription Server Selection"
Cohesion: 0.15
Nodes (7): _link(), test_subscription_add_remote_title_and_deduplication(), test_subscription_update_remote_title_and_custom_overrides(), test_subscription_import_drops_insecure_flag(), test_subscription_pinned_cert_does_not_disable_singbox_tls(), test_multinode_same_host_and_format_parsing(), SubscriptionManager

### Community 71 - "Keyboard Navigation"
Cohesion: 0.16
Nodes (3): test_keyboard_nav_and_search_respect_reduced_motion(), test_ctrl_f_search_toggle_and_focus(), TaskbarView

### Community 72 - "Multihop Selection"
Cohesion: 0.21
Nodes (13): item_by_key(), node(), test_alt_click_selects_and_clears_without_touching_live_connection(), test_alt_on_ping_animation_surface_does_not_dispatch_ordinary_click(), test_configure_shortcut_is_gone_and_status_badge_is_not_an_action(), test_draft_dialog_does_not_offer_live_connection_swap(), test_keyboard_dialog_can_apply_prefilled_pair_without_connecting(), test_prepared_pair_never_becomes_a_single_hop_on_main_connect() (+5 more)

### Community 74 - "Traffic Speed Display"
Cohesion: 0.18
Nodes (6): _app(), test_format_speed_units(), test_screen_main_traffic_widget_visibility_and_position(), test_traffic_speed_widget_updates_and_resets(), TrafficSpeedWidget, format_speed()

### Community 76 - "Tray Pause Tests"
Cohesion: 0.12
Nodes (4): pause_context(), test_kill_switch_blocks_pause_and_never_touches_rules(), test_tray_pause_uses_exact_active_server_even_if_other_row_selected(), test_unavailable_target_cancels_pause_without_changing_servers()

### Community 78 - "Engine Binary Discovery"
Cohesion: 0.13
Nodes (9): EngineBinaryDiscoveryAndUsabilityTest, _magic_for_this_platform(), _make_file(), _binary_name(), _find_binary(), _local_bin_subdir(), _binary_name(), _binary_name() (+1 more)

### Community 79 - "Ping Animation Tests"
Cohesion: 0.16
Nodes (8): _FakeBatchJob, _make_window(), _qapp_available(), _srv(), test_main_window_reentry_guards(), test_panel_ping_all_flow_and_hidden_row(), __init__(), test_ping_result_matches_by_identity_across_rebind()

### Community 81 - "Windows Job Objects"
Cohesion: 0.18
Nodes (7): WinJobTest, assign_process_to_job(), get_engine_job_object(), _get_kernel32(), _IO_COUNTERS, _JOBOBJECT_BASIC_LIMIT_INFORMATION, _JOBOBJECT_EXTENDED_LIMIT_INFORMATION

### Community 83 - "Subscription Progress Indicator"
Cohesion: 0.18
Nodes (3): test_subscription_ui_and_management_flow(), WavyLinearProgressBar, proto_key()

### Community 84 - "TwinSock Profile Tests"
Cohesion: 0.19
Nodes (8): _ss_link(), test_export_import_and_file_safety(), test_share_token_edge_cases_and_tampering(), test_share_token_roundtrips_and_bundles(), test_subscription_and_secret_fields_sealing(), decrypt_share(), encrypt_share(), import_payload()

### Community 90 - "Shared Test Fixtures"
Cohesion: 0.13
Nodes (7): _disable_sub_auto_update(), _drain_qt_threadpool(), _forbid_privileged_commands(), guarded(), _isolate_app_config_dir(), _mock_system_tray_and_elevation(), qapp()

### Community 91 - "Sing-box Version Checks"
Cohesion: 0.17
Nodes (9): test_get_singbox_version_no_binary(), test_get_singbox_version_parses_stdout(), test_get_singbox_version_unknown_on_failure(), test_is_singbox_version_supported(), test_parse_singbox_version_invalid(), test_parse_singbox_version_supported_formats(), get_singbox_version(), is_singbox_version_supported() (+1 more)

### Community 92 - "Theme Specifications"
Cohesion: 0.16
Nodes (7): _harmonize_hue(), tone(), _piecewise_value(), _rgb_to_lch(), _rotated_hue(), _sanitize_degrees(), _srgb_to_linear()

### Community 94 - "Desktop Features and Security"
Cohesion: 0.19
Nodes (13): MPL-2.0, Local profile data, LAN Proxy Gateway, Local SOCKS5 and HTTP proxy, Material 3, Routing profiles, Socksicle на русском, Socksicle Desktop (+5 more)

### Community 95 - "Message Types"
Cohesion: 0.21
Nodes (4): get_card_stylesheet(), get_icon_style(), Icon, resolve_theme()

### Community 96 - "Autostart Lifecycle"
Cohesion: 0.18
Nodes (6): test_autostart_lifecycle_cross_platform(), FindUsableBackendTest, find_usable_backend(), get_autostart_desktop_path(), is_autostart_enabled(), set_autostart()

### Community 97 - "Subscription Failure Tests"
Cohesion: 0.14
Nodes (4): _refusing_open(), mock_open(), test_subscription_manager_sends_stable_installation_hwid(), test_subscription_oversize_and_dns_errors()

### Community 98 - "Windows Accent Colors"
Cohesion: 0.16
Nodes (4): XDGPortalThemeTest, get_portal_color_scheme(), read_portal_setting(), _unwrap_dbus_variant()

### Community 99 - "Tray Menu Tests"
Cohesion: 0.15
Nodes (5): _menu_texts(), _walk(), _qapp_available(), test_collapse_toggle_does_not_rebuild_tray_menu(), test_tray_disconnect_action_requests_disconnect()

### Community 102 - "Profile Bar Tests"
Cohesion: 0.27
Nodes (8): _qapp_available(), test_routing_profile_bar_export_actions(), test_routing_profile_bar_import_action_success(), test_routing_screen_view_with_profile_bar_integration(), test_create_and_clone_routing_profile(), test_get_profile_rules(), test_routing_rule_model(), RoutingRule

### Community 103 - "Startup Signal Handling"
Cohesion: 0.17
Nodes (4): test_excepthook_and_sigint_handlers(), install_excepthook(), install_native_handlers(), setup_sigint_handler()

### Community 104 - "OTA File Transfers"
Cohesion: 0.27
Nodes (8): test_weak_validator_falls_back_to_whole_response(), _copy_body(), download_archive(), advance(), content_length(), fetch(), opened(), sequential()

### Community 105 - "Linux TUN Capabilities"
Cohesion: 0.23
Nodes (6): _make_getcap_output(), fake_run(), TestCapabilities, grant_tun_capabilities(), has_tun_capabilities(), _which()

### Community 106 - "Subscription Refresh Tests"
Cohesion: 0.18
Nodes (4): test_subscription_fetch_and_manager_errors(), test_subscription_ssrf_and_ip_validation(), _drop_untrusted_insecure(), get_last_fetch_error()

### Community 110 - "Connection Animation Tests"
Cohesion: 0.18
Nodes (3): _StartOkEngine, test_connect_disconnect_updates_the_ui(), test_killswitch_async_execution_and_reporting()

### Community 111 - "Settings Persistence"
Cohesion: 0.33
Nodes (3): test_save_settings_is_atomic_and_handles_oserror(), test_share_key_generation_and_persistence(), ServerManager

### Community 114 - "Third-party Licensing"
Cohesion: 0.22
Nodes (10): GPL-3.0, Material Design Symbols, MIT License, PySide6 and Qt 6, Third-party licenses, Лицензии стороннего ПО, Acceptable use, Terms of service (+2 more)

### Community 115 - "Linux TUN Daemon"
Cohesion: 0.24
Nodes (3): TestDaemon, TestWriteConfig, write_config()

### Community 116 - "Connection Thread Dispatch"
Cohesion: 0.20
Nodes (3): test_connection_dispatch_and_threading_contract(), _PauseJob, _ToggleJob

### Community 117 - "Ping Reorder Motion"
Cohesion: 0.40
Nodes (7): prepare(), respond(), test_actually_reorders_and_click_tracks_painted_row(), test_keyboard_and_results_pending_choose_current_row(), test_offscreen_reorder_keeps_active_widgets(), test_reduced_motion_and_non_ping_sort(), test_virtualized_scroll_and_filter_interrupt()

### Community 118 - "Clipboard Shortcut Tests"
Cohesion: 0.20
Nodes (4): test_ctrl_v_auto_import_empty_clipboard(), test_ctrl_v_auto_import_valid_server(), test_ctrl_v_inside_line_edit_performs_paste_without_import(), test_ctrl_v_switches_to_main_tab_when_on_settings()

### Community 119 - "Subscription Redirect Headers"
Cohesion: 0.24
Nodes (6): test_redirect_cross_origin_strips_xhwid(), test_redirect_hop_count_capped(), test_redirect_same_origin_preserves_xhwid(), test_redirect_to_private_blocked(), fake_getaddrinfo(), _SafeRedirectHandler

### Community 120 - "Desktop Engineering Guidelines"
Cohesion: 0.25
Nodes (6): Desktop engineering rules, Graphify code navigation, Proxy DNS routing, Contributing, Offscreen Qt tests, HTTPS subscriptions

### Community 121 - "Dashboard Screenshot"
Cohesion: 0.22
Nodes (9): Search magnifier, Speedometer dial, World map globe, Speed gauge, Home tab, Disconnected proxy and TUN switch, Server protocol and latency, Socksicle server list (+1 more)

### Community 125 - "Linux TUN Configuration"
Cohesion: 0.36
Nodes (3): TestBuildConfig, build_config(), local_rule_sets()

### Community 130 - "Installed Application Discovery"
Cohesion: 0.36
Nodes (4): get_installed_applications(), _parse_desktop_file(), _resolve_linux_icon(), resolve_process_icon()

### Community 132 - "Privacy and Subscriptions"
Cohesion: 0.29
Nodes (7): External subscription updates, Local installation ID, Network traffic no-logs policy, Privacy policy, Voluntary diagnostic sharing, Политика конфиденциальности, Independent subscription providers

### Community 133 - "Windows OTA Updates"
Cohesion: 0.29
Nodes (4): Update rollback, utils.ota_bundle, Windows modular OTA, GitHub Releases

### Community 135 - "TUN Conflict Recovery"
Cohesion: 0.29
Nodes (3): _conflict_manager(), _StubEngine, test_tun_conflict_retry_lifecycle()

### Community 137 - "About Screen Preview"
Cohesion: 0.33
Nodes (6): About information tab, Device and core versions, Socksicle About screen, Support logs, TwinSock key for tws3 links, Purple Socksicle emblem

### Community 138 - "Settings Screen Preview"
Cohesion: 0.33
Nodes (6): Settings gear tab, Appearance and notifications, Connection and routing, Ping and subscription settings, Socksicle settings screen, Tunnel and LAN proxy

### Community 141 - "Connection Test Fixtures"
Cohesion: 0.33
Nodes (4): main_win(), _qapp_available(), vault_env(), _reset()

### Community 147 - "Wintun Permissions"
Cohesion: 0.40
Nodes (5): Wintun License, TUN permissions, Linux Polkit authorization, System-wide TUN, Wintun

### Community 151 - "Subscription Batch Completion"
Cohesion: 0.40
Nodes (3): _finish_subscription_batch(), test_subscription_update_all_coalesces_save(), test_subscription_update_all_emits_updated()

## Knowledge Gaps
- **83 isolated node(s):** `socksicle`, `Политика конфиденциальности`, `Proxy DNS routing`, `Graphify code navigation`, `LAN Proxy Gateway` (+78 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1533 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **101 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tr()` connect `Startup and Localization` to 59 other communities, including `Server Models and Bridges` and `Linux Process Lifecycle`?**
  _High betweenness centrality (0.203) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `M3Theme` (e.g. with `_mock_system_tray_and_elevation()` and `ColorPickerDialogTest`) actually correct?**
  _`M3Theme` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `socksicle`, `Политика конфиденциальности`, `Proxy DNS routing` to the rest of the system?**
  _83 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Server Models and Bridges` be split into smaller, more focused modules?**
  _Cohesion score 0.0393106395100413 - nodes in this community are weakly interconnected._
- **Why does `M3Theme` connect `Settings Theme Transitions` to 47 other communities, including `Server Models and Bridges` and `Linux Process Lifecycle`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `Server` (e.g. with `ResolveEngineRoutingTest` and `TestHysteria2LinkParser`) actually correct?**
  _`Server` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `Linux Process Lifecycle` be split into smaller, more focused modules?**
  _Cohesion score 0.036281859070464766 - nodes in this community are weakly interconnected._

### tr() community connections

Startup and Localization, Server Models and Bridges, Linux Process Lifecycle, Subscription Fetch and Storage, Connection Manager Settings, Sing-box Engine Configuration, Network Latency Probes, Animation and Stylesheets, Active Server Cards, Proxy Link Parsing, Window and QR Overlays, Settings and Server Sorting, Platform Privilege Checks, Message Dialogs, Routing Rule Editor, Main Window Dashboard, Network Kill Switch, Virtual Server Lists, Application Updater, Routing Rule Icons, Application Entry Points, Xray Engine Configuration, TUN Connection Handling, Update Dialog, Legal Notices, Routing Profile Management, Proxy Engine Lifecycle, Settings Theme Transitions, Tray and Overlay Widgets, Color Picker, Sing-box Multihop Chains, Subscription Editor, Engine Selection, Server Row Rendering, Header TUN Controls, Routing Profile Controls, Routing Rule Serialization, Multihop Theme Colors, Desktop Notifications, Floating Taskbar, Routing Application Icons, Routing Screen Persistence, Floating Action Buttons, Server Import Dialog, Settings Scroll Behavior, LAN Proxy Settings, Animated Radio Buttons, Dashboard Traffic and Multihop, Routing Export Dialog, Multihop Selection, Routing Import Dialog, Subscription Management, TwinSock Profile Tests, Telemetry Card, Server Filter Tabs, Message Types, Subscription Refresh Tests, Connection Animation Tests, About Line Artwork, User-facing Errors


### M3Theme community connections

Settings Theme Transitions, Server Models and Bridges, Linux Process Lifecycle, Network Latency Probes, Animation and Stylesheets, Startup and Localization, Window and QR Overlays, Geographic Server Filtering, Settings and Server Sorting, Routing Rule Editor, Main Window Dashboard, Material Color Generation, Virtual Server Lists, Application Updater, Routing Rule Icons, Application Entry Points, Update Dialog, Legal Notices, Routing Profile Management, Tray and Overlay Widgets, Color Picker, Sing-box Multihop Chains, Subscription Editor, Server Row Rendering, Header TUN Controls, Routing Profile Controls, Routing Rule Serialization, Multihop Theme Colors, Desktop Notifications, Routing Screen Persistence, Server Import Dialog, Experimental Power Button, Dashboard Traffic and Multihop, Routing Export Dialog, Routing List Virtualization, Keyboard Navigation, Multihop Selection, Routing Import Dialog, Traffic Speed Display, Ping Animation Tests, Profile Name Dialog, Subscription Progress Indicator, TwinSock Profile Tests, Shared Test Fixtures, Theme Specifications, Message Types, Windows Accent Colors, Profile Bar Tests
