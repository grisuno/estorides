# Symbols (page 9 of 9)
Previous: [SYMBOLS_p8.md](SYMBOLS_p8.md)

| Symbol | Kind | File:Line | Signature |
|--------|------|-----------|-----------|
| `test_run0_preferred_over_sudo` | method | `tests/test_tool_install.py:46` | `def test_run0_preferred_over_sudo(self)` |
| `test_sudo_fallback_when_no_run0` | method | `tests/test_tool_install.py:51` | `def test_sudo_fallback_when_no_run0(self)` |
| `test_tool_available_rejects_bad_name` | method | `tests/test_tool_install.py:167` | `def test_tool_available_rejects_bad_name(self)` |
| `test_unknown_valid_name_never_touches_filesystem` | method | `tests/test_tool_install.py:114` | `def test_unknown_valid_name_never_touches_filesystem(self)` |
| `test_verify_fails_after_install` | method | `tests/test_tool_install.py:91` | `def test_verify_fails_after_install(self, no_network)` |
| `write` | function | `tests/test_tool_install.py:177` | `def write(body)` |
| `TestAuditTrail` | class | `tests/test_tool_runner.py:455` | `class TestAuditTrail` |
| `TestConfidenceRange` | class | `tests/test_tool_runner.py:176` | `class TestConfidenceRange` |
| `TestErrorResultFields` | class | `tests/test_tool_runner.py:196` | `class TestErrorResultFields` |
| `TestGenericEntityScan` | class | `tests/test_tool_runner.py:519` | `class TestGenericEntityScan` |
| `TestHappyPathNmap` | class | `tests/test_tool_runner.py:34` | `class TestHappyPathNmap` |
| `TestInjectionBlocked` | class | `tests/test_tool_runner.py:43` | `class TestInjectionBlocked` |
| `TestNoArgs` | class | `tests/test_tool_runner.py:141` | `class TestNoArgs` |
| `TestNonZeroExit` | class | `tests/test_tool_runner.py:159` | `class TestNonZeroExit` |
| `TestOutputSha1` | class | `tests/test_tool_runner.py:168` | `class TestOutputSha1` |
| `TestOutputTruncation` | class | `tests/test_tool_runner.py:183` | `class TestOutputTruncation` |
| `TestProcessIsolation` | class | `tests/test_tool_runner.py:266` | `class TestProcessIsolation` |
| `TestRefusalMessages` | class | `tests/test_tool_runner.py:499` | `class TestRefusalMessages` |
| `TestTargetValidation` | class | `tests/test_tool_runner.py:153` | `class TestTargetValidation` |
| `TestTimeout` | class | `tests/test_tool_runner.py:95` | `class TestTimeout` |
| `TestToolNotAllowed` | class | `tests/test_tool_runner.py:129` | `class TestToolNotAllowed` |
| `TestToolNotFound` | class | `tests/test_tool_runner.py:110` | `class TestToolNotFound` |
| `_Script` | class | `tests/test_tool_runner.py:228` | `class _Script` |
| `__init__` | method | `tests/test_tool_runner.py:231` | `def __init__(self, tmp_path, monkeypatch)` |
| `_alive` | function | `tests/test_tool_runner.py:250` | `def _alive(pid)` |
| `_gone` | function | `tests/test_tool_runner.py:258` | `def _gone(pid)` |
| `_only` | function | `tests/test_tool_runner.py:29` | `def _only()` |
| `broken` | function | `tests/test_tool_runner.py:487` | `def broken()` |
| `fake` | function | `tests/test_tool_runner.py:395` | `def fake(_cmd)` |
| `refuse` | function | `tests/test_tool_runner.py:308` | `def refuse(_pgid, _sig)` |
| `run` | method | `tests/test_tool_runner.py:235` | `def run(self, body)` |
| `script` | function | `tests/test_tool_runner.py:246` | `def script(tmp_path, monkeypatch)` |
| `test_a_daemon_from_before_is_left_alone` | method | `tests/test_tool_runner.py:419` | `def test_a_daemon_from_before_is_left_alone(self, script)` |
| `test_a_daemon_it_leaves_behind_is_killed` | method | `tests/test_tool_runner.py:415` | `def test_a_daemon_it_leaves_behind_is_killed(self, script)` |
| `test_audit_hash_and_entities_describe_stdout` | method | `tests/test_tool_runner.py:355` | `def test_audit_hash_and_entities_describe_stdout(self, script)` |
| `test_backtick_in_arg_rejected` | method | `tests/test_tool_runner.py:64` | `def test_backtick_in_arg_rejected(self)` |
| `test_confidence_in_bounds` | method | `tests/test_tool_runner.py:177` | `def test_confidence_in_bounds(self)` |
| `test_confidence_is_bounded` | method | `tests/test_tool_runner.py:365` | `def test_confidence_is_bounded(self, script)` |
| `test_control_char_rejected_by_validation` | method | `tests/test_tool_runner.py:154` | `def test_control_char_rejected_by_validation(self)` |
| `test_cwd_is_honoured` | method | `tests/test_tool_runner.py:373` | `def test_cwd_is_honoured(self, script, tmp_path)` |
| `test_default_and_maximum_timeout` | method | `tests/test_tool_runner.py:390` | `def test_default_and_maximum_timeout(self, script, monkeypatch)` |
| `test_disallowed_tool_rejected` | method | `tests/test_tool_runner.py:130` | `def test_disallowed_tool_rejected(self)` |
| `test_dollar_paren_in_arg_rejected` | method | `tests/test_tool_runner.py:74` | `def test_dollar_paren_in_arg_rejected(self)` |
| `test_each_outcome_is_logged` | method | `tests/test_tool_runner.py:458` | `def test_each_outcome_is_logged(self, script, caplog)` |
| `test_each_pattern` | method | `tests/test_tool_runner.py:527` | `def test_each_pattern(self, text, expected)` |
| `test_empty_args_returns_error` | method | `tests/test_tool_runner.py:142` | `def test_empty_args_returns_error(self)` |
| `test_error_result_has_fields` | method | `tests/test_tool_runner.py:197` | `def test_error_result_has_fields(self)` |
| `test_failure_keeps_stdout_and_stderr` | method | `tests/test_tool_runner.py:328` | `def test_failure_keeps_stdout_and_stderr(self, script)` |
| `test_failure_without_stderr_shows_the_last_line` | method | `tests/test_tool_runner.py:339` | `def test_failure_without_stderr_shows_the_last_line(self, script, command, message)` |
| `test_injection_error_has_fields` | method | `tests/test_tool_runner.py:216` | `def test_injection_error_has_fields(self)` |
| `test_messages` | method | `tests/test_tool_runner.py:502` | `def test_messages(self, monkeypatch)` |
| `test_missing_and_unrunnable_binaries_are_logged` | method | `tests/test_tool_runner.py:484` | `def test_missing_and_unrunnable_binaries_are_logged(self, script, caplog, monkeypatch)` |
| `test_newline_in_arg_rejected` | method | `tests/test_tool_runner.py:84` | `def test_newline_in_arg_rejected(self)` |
| `test_nmap_version_query_succeeds` | method | `tests/test_tool_runner.py:160` | `def test_nmap_version_query_succeeds(self)` |
| `test_output_buffered_at_exit_is_not_lost` | method | `tests/test_tool_runner.py:444` | `def test_output_buffered_at_exit_is_not_lost(self)` |
| `test_output_exactly_at_the_cap_is_not_truncated` | method | `tests/test_tool_runner.py:286` | `def test_output_exactly_at_the_cap_is_not_truncated(self, script)` |
| `test_own_session` | method | `tests/test_tool_runner.py:409` | `def test_own_session(self, script)` |
| `test_pipe_in_arg_rejected` | method | `tests/test_tool_runner.py:54` | `def test_pipe_in_arg_rejected(self)` |
| `test_run_tool_returns_result` | method | `tests/test_tool_runner.py:35` | `def test_run_tool_returns_result(self)` |
| `test_s10_stdin_is_empty` | method | `tests/test_tool_runner.py:316` | `def test_s10_stdin_is_empty(self, script)` |
| `test_s11_noisy_stderr_does_not_kill_the_tool` | method | `tests/test_tool_runner.py:321` | `def test_s11_noisy_stderr_does_not_kill_the_tool(self, script)` |
| `test_s7_secrets_never_reach_the_tool` | method | `tests/test_tool_runner.py:267` | `def test_s7_secrets_never_reach_the_tool(self, script, monkeypatch)` |
| `test_s8_endless_writer_is_cut_at_the_cap` | method | `tests/test_tool_runner.py:277` | `def test_s8_endless_writer_is_cut_at_the_cap(self, script)` |
| `test_s9_normal_exit_leaves_no_child` | method | `tests/test_tool_runner.py:298` | `def test_s9_normal_exit_leaves_no_child(self, script, tmp_path)` |
| `test_s9_timeout_kills_children` | method | `tests/test_tool_runner.py:291` | `def test_s9_timeout_kills_children(self, script, tmp_path)` |
| `test_semicolon_in_arg_rejected` | method | `tests/test_tool_runner.py:44` | `def test_semicolon_in_arg_rejected(self)` |
| `test_setuid_tool_that_cannot_be_killed_is_not_an_error` | method | `tests/test_tool_runner.py:305` | `def test_setuid_tool_that_cannot_be_killed_is_not_an_error(self, script, monkeypatch)` |
| `test_sha1_is_valid_hex` | method | `tests/test_tool_runner.py:169` | `def test_sha1_is_valid_hex(self)` |
| `test_silent_tool_times_out_on_time` | method | `tests/test_tool_runner.py:385` | `def test_silent_tool_times_out_on_time(self, script)` |
| `test_stderr_of_a_successful_tool_is_not_an_error` | method | `tests/test_tool_runner.py:350` | `def test_stderr_of_a_successful_tool_is_not_an_error(self, script)` |
| `test_stdin_of_the_host_is_never_shared` | method | `tests/test_tool_runner.py:428` | `def test_stdin_of_the_host_is_never_shared(self, script)` |
| `test_tool_not_on_filesystem_returns_error` | method | `tests/test_tool_runner.py:111` | `def test_tool_not_on_filesystem_returns_error(self)` |
| `test_tool_that_closes_its_pipes_still_times_out` | method | `tests/test_tool_runner.py:378` | `def test_tool_that_closes_its_pipes_still_times_out(self, script)` |
| `test_tool_that_exceeds_timeout_returns_tool_timeout` | method | `tests/test_tool_runner.py:96` | `def test_tool_that_exceeds_timeout_returns_tool_timeout(self)` |
| `test_truncated_flag_when_output_exceeds_limit` | method | `tests/test_tool_runner.py:184` | `def test_truncated_flag_when_output_exceeds_limit(self)` |
| `test_undecodable_output_is_replaced` | method | `tests/test_tool_runner.py:345` | `def test_undecodable_output_is_replaced(self, script)` |
| `Fake` | class | `tests/test_transforms.py:13` | `class Fake` |
| `_mock_resolver` | function | `tests/test_transforms.py:10` | `def _mock_resolver(monkeypatch, nodes, links, root_id)` |
| `_repo_transforms_dir` | function | `tests/test_transforms.py:130` | `def _repo_transforms_dir()` |
| `resolve` | method | `tests/test_transforms.py:14` | `def resolve(self, t, v)` |
| `test_s1_ip_to_bgp_happy` | function | `tests/test_transforms.py:20` | `def test_s1_ip_to_bgp_happy(monkeypatch)` |
| `test_s2_empty_osiris_no_raise` | function | `tests/test_transforms.py:35` | `def test_s2_empty_osiris_no_raise(monkeypatch)` |
| `test_s3_unknown_transform_id` | function | `tests/test_transforms.py:47` | `def test_s3_unknown_transform_id()` |
| `test_s4_runner_exception_fail_closed` | function | `tests/test_transforms.py:53` | `def test_s4_runner_exception_fail_closed()` |
| `test_s5_rich_metadata_sorted` | function | `tests/test_transforms.py:67` | `def test_s5_rich_metadata_sorted()` |
| `test_s6_input_limits_and_stream_shape` | function | `tests/test_transforms.py:80` | `def test_s6_input_limits_and_stream_shape()` |
| `test_s7_yaml_transform_no_code` | function | `tests/test_transforms.py:96` | `def test_s7_yaml_transform_no_code(monkeypatch, tmp_path)` |
| `test_s8_yaml_catalog_complete_and_substituted` | function | `tests/test_transforms.py:135` | `def test_s8_yaml_catalog_complete_and_substituted()` |
| `TestIntegrationTierPipeline` | class | `tests/test_ui_professional.py:261` | `class TestIntegrationTierPipeline` |
| `TestS10XSSSafe` | class | `tests/test_ui_professional.py:243` | `class TestS10XSSSafe` |
| `TestS1LoadingAnimation` | class | `tests/test_ui_professional.py:63` | `class TestS1LoadingAnimation` |
| `TestS2CriticalExpanded` | class | `tests/test_ui_professional.py:92` | `class TestS2CriticalExpanded` |
| `TestS3NoiseCollapsed` | class | `tests/test_ui_professional.py:118` | `class TestS3NoiseCollapsed` |
| `TestS4ToggleExpandCollapse` | class | `tests/test_ui_professional.py:142` | `class TestS4ToggleExpandCollapse` |
| `TestS5FallbackFlatView` | class | `tests/test_ui_professional.py:156` | `class TestS5FallbackFlatView` |
| `TestS6LoadingTimeout` | class | `tests/test_ui_professional.py:174` | `class TestS6LoadingTimeout` |
| `TestS7HoverEffect` | class | `tests/test_ui_professional.py:183` | `class TestS7HoverEffect` |
| `TestS8FadeInTransition` | class | `tests/test_ui_professional.py:196` | `class TestS8FadeInTransition` |
| `TestS9SecurityCSP` | class | `tests/test_ui_professional.py:210` | `class TestS9SecurityCSP` |
| `_render_index` | function | `tests/test_ui_professional.py:26` | `def _render_index()` |
| `_simulate_tiered_data` | function | `tests/test_ui_professional.py:38` | `def _simulate_tiered_data()` |
| `test_aria_attributes_in_js` | method | `tests/test_ui_professional.py:143` | `def test_aria_attributes_in_js(self)` |
| `test_critical_css_classes_exist` | method | `tests/test_ui_professional.py:104` | `def test_critical_css_classes_exist(self)` |
| `test_critical_tier_data` | method | `tests/test_ui_professional.py:95` | `def test_critical_tier_data(self)` |
| `test_escape_html_function_exists` | method | `tests/test_ui_professional.py:244` | `def test_escape_html_function_exists(self)` |
| `test_escape_html_properly_defined` | method | `tests/test_ui_professional.py:248` | `def test_escape_html_properly_defined(self)` |
| `test_every_group_has_required_fields` | method | `tests/test_ui_professional.py:267` | `def test_every_group_has_required_fields(self)` |
| `test_fade_in_css_exists` | method | `tests/test_ui_professional.py:197` | `def test_fade_in_css_exists(self)` |
| `test_js_fallback_logic` | method | `tests/test_ui_professional.py:157` | `def test_js_fallback_logic(self)` |
| `test_js_show_working_indicator_exists` | method | `tests/test_ui_professional.py:82` | `def test_js_show_working_indicator_exists(self)` |
| `test_js_toggle_function_exists` | method | `tests/test_ui_professional.py:133` | `def test_js_toggle_function_exists(self)` |
| `test_loading_css_defined` | method | `tests/test_ui_professional.py:73` | `def test_loading_css_defined(self)` |
| `test_loading_elements_exist` | method | `tests/test_ui_professional.py:66` | `def test_loading_elements_exist(self)` |
| `test_no_inline_style_in_template` | method | `tests/test_ui_professional.py:221` | `def test_no_inline_style_in_template(self)` |
| `test_no_inline_style_in_tier_badge` | method | `tests/test_ui_professional.py:211` | `def test_no_inline_style_in_tier_badge(self)` |
| `test_no_onclick_attributes` | method | `tests/test_ui_professional.py:232` | `def test_no_onclick_attributes(self)` |
| `test_noise_css_classes_exist` | method | `tests/test_ui_professional.py:126` | `def test_noise_css_classes_exist(self)` |
| `test_noise_tier_data` | method | `tests/test_ui_professional.py:119` | `def test_noise_tier_data(self)` |
| `test_results_use_fade_in` | method | `tests/test_ui_professional.py:202` | `def test_results_use_fade_in(self)` |
| `test_scores_are_normalised` | method | `tests/test_ui_professional.py:279` | `def test_scores_are_normalised(self)` |
| `test_show_toast_exists` | method | `tests/test_ui_professional.py:175` | `def test_show_toast_exists(self)` |
| `test_tier_group_hover_css` | method | `tests/test_ui_professional.py:184` | `def test_tier_group_hover_css(self)` |
| `test_tier_label_uses_text_content` | method | `tests/test_ui_professional.py:253` | `def test_tier_label_uses_text_content(self)` |
| `test_tier_summary_accuracy` | method | `tests/test_ui_professional.py:262` | `def test_tier_summary_accuracy(self)` |
| `test_tiers_missing_returns_empty` | method | `tests/test_ui_professional.py:162` | `def test_tiers_missing_returns_empty(self)` |
| `test_toggle_uses_role_button` | method | `tests/test_ui_professional.py:148` | `def test_toggle_uses_role_button(self)` |
| `test_transition_on_tier_group` | method | `tests/test_ui_professional.py:188` | `def test_transition_on_tier_group(self)` |
| `TestHiddenContract` | class | `tests/test_ui_visibility.py:25` | `class TestHiddenContract` |
| `TestOutputEscaping` | class | `tests/test_ui_visibility.py:54` | `class TestOutputEscaping` |
| `_js` | function | `tests/test_ui_visibility.py:21` | `def _js()` |
| `test_css_enforces_hidden` | method | `tests/test_ui_visibility.py:26` | `def test_css_enforces_hidden(self)` |
| `test_entity_list_escapes_type_and_source` | method | `tests/test_ui_visibility.py:55` | `def test_entity_list_escapes_type_and_source(self)` |
| `test_fusion_detail_escapes_intel_level_and_lists` | method | `tests/test_ui_visibility.py:60` | `def test_fusion_detail_escapes_intel_level_and_lists(self)` |
| `test_no_inline_display_reveal_of_hidden_overlays` | method | `tests/test_ui_visibility.py:34` | `def test_no_inline_display_reveal_of_hidden_overlays(self)` |
| `test_setvisible_clears_hidden_attribute` | method | `tests/test_ui_visibility.py:29` | `def test_setvisible_clears_hidden_attribute(self)` |
| `test_tooltip_and_menu_use_setvisible` | method | `tests/test_ui_visibility.py:47` | `def test_tooltip_and_menu_use_setvisible(self)` |
| `TestLayers` | class | `tests/test_user_catalog.py:40` | `class TestLayers` |
| `TestQueries` | class | `tests/test_user_catalog.py:199` | `class TestQueries` |
| `TestRefusals` | class | `tests/test_user_catalog.py:87` | `class TestRefusals` |
| `TestS7Secrets` | class | `tests/test_user_catalog.py:121` | `class TestS7Secrets` |
| `TestWeb` | class | `tests/test_user_catalog.py:293` | `class TestWeb` |
| `TestWords` | class | `tests/test_user_catalog.py:168` | `class TestWords` |
| `TestYamlFolder` | class | `tests/test_user_catalog.py:231` | `class TestYamlFolder` |
| `client` | method | `tests/test_user_catalog.py:295` | `def client(self, reg, monkeypatch)` |
| `reg` | function | `tests/test_user_catalog.py:26` | `def reg(tmp_path)` |
| `src` | function | `tests/test_user_catalog.py:16` | `def src(name)` |
| `test_a_secret_is_found_anywhere_in_the_request` | method | `tests/test_user_catalog.py:154` | `def test_a_secret_is_found_anywhere_in_the_request(self, reg, part)` |
| `test_bad_entries_do_not_hide_the_next_ones` | method | `tests/test_user_catalog.py:200` | `def test_bad_entries_do_not_hide_the_next_ones(self, reg)` |
| `test_broken_copy_keeps_the_shipped_one` | method | `tests/test_user_catalog.py:78` | `def test_broken_copy_keeps_the_shipped_one(self, reg)` |
| `test_by_category_and_filter` | method | `tests/test_user_catalog.py:207` | `def test_by_category_and_filter(self, reg)` |
| `test_create_edit_rename_disable_restore` | method | `tests/test_user_catalog.py:314` | `def test_create_edit_rename_disable_restore(self, client, reg)` |
| `test_errors_are_explained` | method | `tests/test_user_catalog.py:337` | `def test_errors_are_explained(self, client, body)` |
| `test_failed_write_leaves_everything_as_it_was` | method | `tests/test_user_catalog.py:246` | `def test_failed_write_leaves_everything_as_it_was(self, tmp_path)` |
| `test_fields_keep_their_order_and_accents` | method | `tests/test_user_catalog.py:240` | `def test_fields_keep_their_order_and_accents(self, tmp_path)` |
| `test_file_named_like_another_entry_is_not_lost` | method | `tests/test_user_catalog.py:277` | `def test_file_named_like_another_entry_is_not_lost(self, tmp_path)` |
| `test_file_placed_by_hand` | method | `tests/test_user_catalog.py:144` | `def test_file_placed_by_hand(self, reg)` |
| `test_files` | method | `tests/test_user_catalog.py:182` | `def test_files(self, tmp_path)` |
| `test_loading_creates_nothing` | method | `tests/test_user_catalog.py:41` | `def test_loading_creates_nothing(self, reg)` |
| `test_new_source_is_deleted_for_good` | method | `tests/test_user_catalog.py:67` | `def test_new_source_is_deleted_for_good(self, reg)` |
| `test_own_key_goes_anywhere` | method | `tests/test_user_catalog.py:137` | `def test_own_key_goes_anywhere(self, reg)` |
| `test_private_file_and_backup` | method | `tests/test_user_catalog.py:254` | `def test_private_file_and_backup(self, tmp_path)` |
| `test_put_replaces_the_entry_wherever_it_is` | method | `tests/test_user_catalog.py:271` | `def test_put_replaces_the_entry_wherever_it_is(self, tmp_path)` |
| `test_registry` | method | `tests/test_user_catalog.py:171` | `def test_registry(self, reg)` |
| `test_registry_is_usable_before_and_without_loading` | method | `tests/test_user_catalog.py:224` | `def test_registry_is_usable_before_and_without_loading(self, tmp_path)` |
| `test_rename_onto_an_existing_name` | method | `tests/test_user_catalog.py:101` | `def test_rename_onto_an_existing_name(self, reg)` |
| `test_repeated_name` | method | `tests/test_user_catalog.py:190` | `def test_repeated_name(self, reg)` |
| `test_s1_edit_makes_a_user_copy` | method | `tests/test_user_catalog.py:44` | `def test_s1_edit_makes_a_user_copy(self, reg)` |
| `test_s2_remove_restores_the_shipped_one` | method | `tests/test_user_catalog.py:53` | `def test_s2_remove_restores_the_shipped_one(self, reg)` |
| `test_s3_disable_and_enable` | method | `tests/test_user_catalog.py:60` | `def test_s3_disable_and_enable(self, reg)` |
| `test_s4_other_documents_survive` | method | `tests/test_user_catalog.py:263` | `def test_s4_other_documents_survive(self, tmp_path)` |
| `test_s5_rename` | method | `tests/test_user_catalog.py:73` | `def test_s5_rename(self, reg)` |
| `test_s6_nothing_is_written` | method | `tests/test_user_catalog.py:93` | `def test_s6_nothing_is_written(self, reg, data, replaces)` |
| `test_s8_every_route_needs_the_token` | method | `tests/test_user_catalog.py:304` | `def test_s8_every_route_needs_the_token(self, client)` |
| `test_same_host_is_fine` | method | `tests/test_user_catalog.py:134` | `def test_same_host_is_fine(self, reg)` |
| `test_schema_and_page` | method | `tests/test_user_catalog.py:358` | `def test_schema_and_page(self, client)` |
| `test_shipped_cannot_be_removed` | method | `tests/test_user_catalog.py:107` | `def test_shipped_cannot_be_removed(self, reg)` |
| `test_shipped_key_only_to_its_own_host` | method | `tests/test_user_catalog.py:129` | `def test_shipped_key_only_to_its_own_host(self, reg, tool)` |
| `test_summary` | method | `tests/test_user_catalog.py:214` | `def test_summary(self, reg)` |
| `test_template_variables_are_secrets_too` | method | `tests/test_user_catalog.py:140` | `def test_template_variables_are_secrets_too(self, reg)` |
| `test_the_search_goes_through_every_file` | method | `tests/test_user_catalog.py:232` | `def test_the_search_goes_through_every_file(self, tmp_path)` |
| `test_unknown_and_shipped` | method | `tests/test_user_catalog.py:342` | `def test_unknown_and_shipped(self, client)` |
| `test_unknown_name` | method | `tests/test_user_catalog.py:116` | `def test_unknown_name(self, reg, call)` |
| `test_unreadable_neighbour_is_ignored` | method | `tests/test_user_catalog.py:283` | `def test_unreadable_neighbour_is_ignored(self, tmp_path)` |
| `test_unsafe_name` | method | `tests/test_user_catalog.py:288` | `def test_unsafe_name(self, tmp_path, name)` |
| `test_validate_writes_nothing` | method | `tests/test_user_catalog.py:351` | `def test_validate_writes_nothing(self, client, reg)` |
| `test_yaml_text_and_export` | method | `tests/test_user_catalog.py:326` | `def test_yaml_text_and_export(self, client)` |
| `user_files` | function | `tests/test_user_catalog.py:36` | `def user_files(reg)` |
| `words` | function | `tests/test_user_catalog.py:161` | `def words(call)` |
| `registry` | function | `tests/test_user_guide.py:22` | `def registry(tmp_path)` |
| `test_five_examples_can_be_saved_from_the_page` | function | `tests/test_user_guide.py:28` | `def test_five_examples_can_be_saved_from_the_page(registry)` |
| `test_no_one_is_told_to_trust_a_shell` | function | `tests/test_user_guide.py:61` | `def test_no_one_is_told_to_trust_a_shell(registry)` |
| `test_readme_counts` | function | `tests/test_user_guide.py:50` | `def test_readme_counts(registry)` |
| `test_skill_templates` | function | `tests/test_user_guide.py:45` | `def test_skill_templates(registry)` |
| `test_the_profile_example_works_with_them` | function | `tests/test_user_guide.py:34` | `def test_the_profile_example_works_with_them(registry, tmp_path)` |
| `TestAttackReadiness` | class | `tests/test_vuln_correlation.py:81` | `class TestAttackReadiness` |
| `TestCriticalPrioritised` | class | `tests/test_vuln_correlation.py:62` | `class TestCriticalPrioritised` |
| `TestDefaultCredentials` | class | `tests/test_vuln_correlation.py:50` | `class TestDefaultCredentials` |
| `TestLocalCveLookup` | class | `tests/test_vuln_correlation.py:94` | `class TestLocalCveLookup` |
| `TestMetasploitAvailable` | class | `tests/test_vuln_correlation.py:31` | `class TestMetasploitAvailable` |
| `TestNginxCveMatch` | class | `tests/test_vuln_correlation.py:21` | `class TestNginxCveMatch` |
| `TestNoVersionMatch` | class | `tests/test_vuln_correlation.py:71` | `class TestNoVersionMatch` |
| `TestUnknownTechnology` | class | `tests/test_vuln_correlation.py:41` | `class TestUnknownTechnology` |
| `_make_tech` | function | `tests/test_vuln_correlation.py:16` | `def _make_tech(name, version)` |
| `test_apache_struts_has_metasploit` | method | `tests/test_vuln_correlation.py:32` | `def test_apache_struts_has_metasploit(self)` |
| `test_exploit_available_increases_score` | method | `tests/test_vuln_correlation.py:82` | `def test_exploit_available_increases_score(self)` |
| `test_jenkins_has_default_admin` | method | `tests/test_vuln_correlation.py:51` | `def test_jenkins_has_default_admin(self)` |
| `test_known_tech_in_local_table` | method | `tests/test_vuln_correlation.py:95` | `def test_known_tech_in_local_table(self)` |
| `test_most_critical_is_highest_cvss` | method | `tests/test_vuln_correlation.py:63` | `def test_most_critical_is_highest_cvss(self)` |
| `test_no_version_reduces_confidence` | method | `tests/test_vuln_correlation.py:72` | `def test_no_version_reduces_confidence(self)` |
| `test_returns_cves_for_nginx` | method | `tests/test_vuln_correlation.py:22` | `def test_returns_cves_for_nginx(self)` |
| `test_unknown_tech_returns_empty` | method | `tests/test_vuln_correlation.py:42` | `def test_unknown_tech_returns_empty(self)` |
| `TestWH1Missing` | class | `tests/test_web_helpers.py:24` | `class TestWH1Missing` |
| `TestWH2Present` | class | `tests/test_web_helpers.py:39` | `class TestWH2Present` |
| `TestWH3Ordering` | class | `tests/test_web_helpers.py:54` | `class TestWH3Ordering` |
| `TestWH4Sse` | class | `tests/test_web_helpers.py:72` | `class TestWH4Sse` |
| `_app` | function | `tests/test_web_helpers.py:17` | `def _app()` |
| `stream` | function | `tests/test_web_helpers.py:77` | `def stream()` |
| `test_guard_runs_after_auth` | method | `tests/test_web_helpers.py:55` | `def test_guard_runs_after_auth(self)` |
| `test_missing_service_edges_503` | method | `tests/test_web_helpers.py:25` | `def test_missing_service_edges_503(self)` |
| `test_present_service_passes` | method | `tests/test_web_helpers.py:40` | `def test_present_service_passes(self)` |
| `test_sse_headers` | method | `tests/test_web_helpers.py:73` | `def test_sse_headers(self)` |
| `view` | function | `tests/test_web_helpers.py:31` | `def view()` |
| `view` | function | `tests/test_web_helpers.py:46` | `def view()` |
| `view` | function | `tests/test_web_helpers.py:63` | `def view()` |
| `test_blueprint_registered` | function | `tests/test_web_tools_blueprint.py:16` | `def test_blueprint_registered()` |
| `test_install_route_rejects_bad_binary` | function | `tests/test_web_tools_blueprint.py:34` | `def test_install_route_rejects_bad_binary()` |
| `test_tools_rules_present` | function | `tests/test_web_tools_blueprint.py:5` | `def test_tools_rules_present()` |
| `test_unknown_tool_install_reaches_view` | function | `tests/test_web_tools_blueprint.py:23` | `def test_unknown_tool_install_reaches_view()` |
| `main` | function | `tools/split_sources.py:19` | `def main()` |
| `collect` | function | `tools/sync_docs.py:20` | `def collect()` |
| `main` | function | `tools/sync_docs.py:36` | `def main(argv)` |

