# BLENDER 3D FACTORY PIPELINE (`BLENDER_PIPELINE.md`)

## 1. Cấu hình Môi trường & Kiểm tra (`scripts/doctor.py`)
- Đường dẫn Blender cấu hình qua biến môi trường `BLENDER_EXECUTABLE` trong `.env`.
- Phiên bản đã cài đặt và kiểm chứng: **Blender 4.5.17 LTS** (`D:\AI_nenmong\tools\blender-4.5.17-windows-x64\blender.exe`), FFmpeg 9.0.2.
- Chạy kiểm tra môi trường: `.\.venv\Scripts\python.exe scripts\doctor.py` hoặc từ UI `/factory` nhấn **Chạy Kiểm tra Môi trường (Doctor)**.

## 2. Schemas & Profiles
- `packages/schemas/scene_spec.schema.json`: Ràng buộc cấu trúc SceneSpec (đơn vị, hệ tọa độ, tầng địa chất, thiết bị, cấu kiện, camera, các giai đoạn `stages`, `simulation_level`, `source_info`).
- `packages/schemas/storyboard.schema.json`: Ràng buộc kịch bản phân cảnh, góc quay, chuyển động, lời thuyết minh tiếng Việt (`narration_vi`) và phụ đề (`subtitle_vi`).
- `blender/render_profiles/profiles.json`: 4 cấu hình (`draft`, `standard`, `high_quality`, `mobile`). Sử dụng engine `BLENDER_EEVEE_NEXT` (hoặc `CYCLES` cho `high_quality`).

## 3. Thư viện Sinh Mô hình & Chiếu sáng (`blender/asset_generators/geotech_generators.py`)
Xây dựng PBR procedural material graph, môi trường ánh sáng bầu trời vật lý (Sky Shader + 4-point rig + AgX) và tách procedural node links khi xuất WebGL `.GLB`:
- Địa tầng mặt cắt địa chất gợn sóng kèm mực nước ngầm & mặt bằng công trường đô thị (`generate_soil_layers()`, `generate_construction_site()`, `build_urban_building()`, `build_gravity_dam()`).
- Chương 1: Trụ đất 3 pha & so sánh 4 loại móng (`build_three_phase_column()`, `generate_foundation()`).
- Chương 2: Máy cắm bấc thấm & lưới PVD/đệm cát/gia tải (`build_pvd_rig()`, `generate_vertical_drain_grid()`), Máy khoan trộn sâu CDM & Jet Grouting & trạm trộn (`build_dsm_rig()`, `build_jet_grout_rig()`, `build_grout_station()`), Đầm lăn bề mặt (`build_surface_compaction_site()`), Đầm nện 15T (`build_dynamic_compaction_rig()`), Đầm chấn động sâu Vibroflot (`build_vibroflot_rig()`), Thay thế lớp đệm cát & vải địa (`build_soil_replacement_site()`), Cố kết chân không màng kín khí (`build_vacuum_consolidation_site()`), Cọc cát & Cọc tre/tràm (`build_sand_bamboo_piles()`).
- Chương 3: Đập trọng lực, hành lang phụt vữa nền đá, màn chống thấm, mũi tên dòng thấm (`build_gravity_dam()`, `generate_grout_curtain()`, `build_3d_arrows()`), Ống măng séc & Tampon kép nền cát sỏi (`build_sleeve_pipe_detail()`), Tường hào Bentonite (`build_diaphragm_trench_or_barrette_rig(mode="bentonite")`).
- Chương 4: Máy khoan xoay cần Kelly, Cẩu xích, Xe bồn trộn bê tông, Lồng thép xoắn & Tremie (`build_drilling_rig()`, `build_crawler_crane()`, `build_concrete_mixer_truck()`, `build_slurry_plant()`, `generate_bored_pile()`, `generate_rebar_cage()`), Dàn đóng cọc búa diesel (`build_pile_driver_rig()`), Robot ép cọc tĩnh (`build_static_pile_press()`), Búa rung cao tần & Cọc thép H/ống (`build_vibratory_and_steel_pile_rig()`).
- Chương 5: Cừ thép Larsen lượn sóng, Hệ giằng chống chữ H, Neo đất dự ứng lực bầu neo, Máy đào, Máy khoan neo xiên 20° & Kích rỗng tâm (`_add_corrugated_larsen_sheet()`, `generate_sheet_pile_wall()`, `generate_excavation()`, `generate_ground_anchor()`, `build_excavator()`, `build_anchor_drill_jack_rig()`), Tường Barrette hai ống tremie (`build_diaphragm_trench_or_barrette_rig(mode="barrette")`), Sàn chống Top-Down Kingpost & sự cố (`build_topdown_kingpost_and_defects()`), Cừ BTCT dự ứng lực xói nước & Bê tông bịt đáy dưới nước (`build_pc_sheet_pile_and_seal_plug()`).
- Chương 6: Công trường BIM 4D phân kỳ tiến độ, Clash Detection & Mạng IoT (`build_bim4d_iot_site()`) và Mô phỏng chuyển vị đào sâu PLAXIS (`build_pc_sheet_pile_and_seal_plug(mode="plaxis_fem")`).
- Bộ sinh Thiết bị Kiểm tra QC Cọc & Bàn xoay Studio (`build_pile_qc_kit()`, `blender/pipeline/render_equipment_assets.py` -> kết xuất **36/36 máy móc, thiết bị & cấu kiện** kèm ảnh `.webp` và file `.glb` độc lập tại `storage/assets/*`).

## 4. Toàn bộ 45 Cảnh Quy trình 3D Đã Kết Xuất Hoàn Chỉnh (`ASSET_INVENTORY.json`)
Định nghĩa đặc tả `SceneSpec` trong `blender/scene_templates/foundation_scenes.py`, `extended_scenes.py` và `part2_scenes.py`; chạy `.\.venv\Scripts\python.exe scripts\run_blender_factory_batch.py --profile draft` đã tạo đủ `.blend`, `.glb`, `.mp4`, `.vtt`, `.srt`, `preview.webp`, `thumbnail.webp` cho **45/45** mô phỏng:
1. `ch1_cau_tao_ba_pha_mong` (`ch1-three-phase-soil-foundations`)
2. `ch2_bac_tham_gia_tai` (`ch2-pvd-preloading-vacuum`)
3. `ch2_coc_xi_mang_dat` (`ch2-soil-cement-dsm-vs-jet`)
4. `ch2_dam_nen_coc_cat_tre` (`ch2-other-soft-ground-methods`)
5. `ch3_khoan_phut_man_chong_tham` (`ch3-grout-curtain-sleeve-pipe`)
6. `ch4_coc_khoan_nhoi` (`ch4-bored-pile-construction`)
7. `ch4_coc_duc_san_ep_dong` (`ch4-precast-driven-press-steel`)
8. `ch5_ho_mong_he_chong_do` (`ch5-deep-excavation-urban`)
9. `ch6_bim_4d_digital_twin` (`ch6-bim4d-iot-digital-twin`)
10. `ch2_dam_nen_sau` (`ch2-dynamic-compaction`)
11. `ch2_dam_nen_be_mat` (`ch2-surface-compaction`)
12. `ch2_dam_chan_dong_sau` (`ch2-vibro-compaction`)
13. `ch2_the_nen_lop_dem` (`ch2-soil-replacement-cushion`)
14. `ch2_co_ket_chan_khong` (`ch2-vacuum-consolidation`)
15. `ch2_coc_cat` (`ch2-sand-piles`)
16. `ch2_coc_tre_tram` (`ch2-bamboo-melaleuca-piles`)
17. `ch2_khoan_tron_sau_cdm` (`ch2-dsm-deep-soil-mixing`)
18. `ch2_jet_grouting` (`ch2-jet-grouting`)
19. `ch3_khoan_phut_nen_da` (`ch3-rock-grouting-curtain`)
20. `ch3_ong_mang_sec_cat_soi` (`ch3-sleeve-pipe-sand-gravel`)
21. `ch3_tuong_hao_bentonite` (`ch3-bentonite-slurry-trench`)
22. `ch4_dong_coc_bua_diesel` (`ch4-driven-precast-pile`)
23. `ch4_ep_coc_tinh` (`ch4-static-pile-pressing`)
24. `ch4_rung_ha_coc` (`ch4-vibratory-pile-driving`)
25. `ch4_thi_cong_coc_thep` (`ch4-steel-pile-construction`)
26. `ch5_cu_larsen_giang_chong` (`ch5-larsen-sheet-pile-strut`)
27. `ch5_cu_bt_du_ung_luc` (`ch5-prestressed-concrete-sheet-pile`)
28. `ch5_tuong_barrette` (`ch5-barrette-diaphragm-wall`)
29. `ch5_neo_trong_dat` (`ch5-ground-anchors`)
30. `ch5_be_tong_bit_day` (`ch5-bottom-sealing-plug`)
31. `ch6_plaxis_staged_analysis` (`ch6-plaxis-staged-analysis`)
32. `ch1_mong_nong_ung_suat` (`ch1-shallow-foundations-stress`)
33. `ch1_nen_yeu_vs_nen_tham` (`ch1-weak-vs-permeable-soil`)
34. `ch2_bac_tham_pvd_don_thuan` (`ch2-pvd-sand-drainage`)
35. `ch2_bac_tham_gia_tai_dat_dap` (`ch2-pvd-surcharge-embankment`)
36. `ch2_kiem_tra_coc_xi_mang_dat` (`ch2-soil-cement-qc`)
37. `ch3_phut_phan_doan_tuan_hoan` (`ch3-grouting-topdown-circulating`)
38. `ch3_su_co_khoan_phut_bang37` (`ch3-grouting-incidents-table37`)
39. `ch4_cau_lap_han_noi_coc` (`ch4-precast-lifting-splicing`)
40. `ch4_coc_nhoi_phuong_phap_kho` (`ch4-bored-pile-dry-method`)
41. `ch4_kiem_tra_sieu_am_osterberg` (`ch4-bored-pile-qc-testing`)
42. `ch5_dao_mai_doc_thoat_nuoc` (`ch5-open-cut-slope-dewatering`)
43. `ch5_top_down_va_su_co_ho_mong` (`ch5-excavation-topdown-hazards`)
44. `ch6_giam_sat_iot_dms_gis` (`ch6-iot-dms-gis-monitoring`)
45. `ch4_su_co_khuyet_tat_coc_nhoi` (`ch4-bored-pile-defects`)
