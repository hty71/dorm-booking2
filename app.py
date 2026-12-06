<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>宿舍分區管理後台</title>
    <style>
        * { box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background-color: #f4f6f9; padding: 12px; margin: 0; color: #1e293b; }
        
        /* 頂部導覽標頭 */
        .header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; background: #1e293b; color: white; padding: 12px 16px; border-radius: 10px; margin-bottom: 16px; gap: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.08); }
        .header h2 { margin: 0; font-size: 16px; line-height: 1.4; }
        .header a { color: #fca5a5; text-decoration: none; font-weight: bold; font-size: 13.5px; background: rgba(255,255,255,0.1); padding: 5px 10px; border-radius: 6px; white-space: nowrap; }
        
        .card { background: white; padding: 16px; border-radius: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.05); margin-bottom: 16px; }
        .card h3 { margin-top: 0; border-bottom: 2px solid #f1f5f9; padding-bottom: 8px; color: #1e293b; font-size: 16px; }
        
        /* 手機版表格滑動容器 */
        .table-responsive {
            width: 100%;
            overflow-x: auto;
            -webkit-overflow-scrolling: touch;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
            margin: 10px 0;
        }
        
        table { width: 100%; border-collapse: collapse; min-width: 820px; background: #fff; }
        th, td { border: 1px solid #e2e8f0; padding: 10px 12px; text-align: left; font-size: 13.5px; white-space: nowrap; }
        th { background-color: #f8fafc; color: #334155; font-weight: bold; }
        tr:nth-child(even) { background-color: #fcfdfe; }
        
        .btn { padding: 7px 12px; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; font-size: 13px; text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 4px; white-space: nowrap; }
        .btn-green { background: #28a745; color: white; }
        .btn-red { background: #dc3545; color: white; }
        .btn-sheets { background: #27ae60; color: white; } 
        label { font-weight: bold; font-size: 13.5px; color: #334155; }
        input, select { padding: 6px 10px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 14px; background: #fff; }
        .chk-box { transform: scale(1.15); cursor: pointer; }
        
        /* 狀態標籤樣式 */
        .status-select { font-weight: bold; padding: 4px 8px; border-radius: 4px; border: 1px solid #ccc; font-size: 12.5px; }
        .status-pending { background-color: #fff3cd; color: #856404; }
        .status-passed { background-color: #d4edda; color: #155724; }
        .status-recheck { background-color: #f8d7da; color: #721c24; }
        
        .slot-edit-box { display: inline-flex; align-items: center; gap: 4px; }

        @keyframes spinLoading {
            to { transform: rotate(360deg); }
        }

        /* 手機版專屬排版優化 */
        @media (max-width: 600px) {
            body { padding: 10px; }
            .header { padding: 12px 14px; }
            .header h2 { font-size: 15px; }
            .card { padding: 14px 12px; margin-bottom: 14px; }
            .card h3 { font-size: 15px; }
            .batch-submit-btn { width: 100%; margin-left: 0 !important; }
            .slot-config-table { min-width: 480px !important; }
            .slot-config-table th, .slot-config-table td { padding: 8px 10px; font-size: 12.5px; }
            .records-action-bar { display: grid !important; grid-template-columns: 1fr 1fr; gap: 8px; }
            .records-action-bar .btn { width: 100%; text-align: center; }
        }
    </style>
</head>
<body>

<div class="header">
    <h2>👑 宿舍管理後台 —【<span style="color:#38bdf8;">{{ session['admin_area'] }}</span>】</h2>
    <a href="/admin/logout">🚪 登出</a>
</div>

<!-- 📢 離宿注意事項編輯區 -->
<div class="card">
    <h3>📢 編輯離宿辦理注意事項 ({{ session['admin_area'] }})</h3>
    <p style="color: #64748b; font-size: 12.5px; margin-top: 4px; margin-bottom: 8px;">
        當學生切換到此樓層時，將即時顯示此公告（支援自動換行）：
    </p>
    <textarea id="announcementInput" rows="3" style="width: 100%; padding: 8px 10px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 13.5px; font-family: inherit; line-height: 1.5;">{{ announcement_content }}</textarea>
    <div style="margin-top: 8px; text-align: right;">
        <button class="btn btn-green" onclick="saveAnnouncement()">
            💾 儲存注意事項
        </button>
    </div>
</div>

<!-- 📅 日期分頁行事曆檢視 -->
<div class="card">
    <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; margin-bottom: 10px; gap: 8px;">
        <h3 style="margin: 0; border: none; padding: 0;">📅 檢查時段行事曆 ({{ session['admin_area'] }})</h3>
        <label style="font-size: 12.5px; font-weight: normal; cursor: pointer; color: #475569; display: inline-flex; align-items: center; gap: 4px;">
            <input type="checkbox" id="toggleEmptySlots" onchange="initAdminScheduleTabs()" checked> 隱藏無人預約時段
        </label>
    </div>
    
    <!-- 日期切換 Tab 標籤 -->
    <div id="admin_date_tabs" style="display: flex; gap: 6px; overflow-x: auto; -webkit-overflow-scrolling: touch; padding-bottom: 6px; margin-bottom: 10px;"></div>

    <!-- 時間軸排程列表 -->
    <div id="admin_schedule_container" style="display: flex; flex-direction: column; gap: 8px;">
        {% for slot_time, st_list in schedule_data.items() %}
            {% set has_st = (st_list|length > 0) %}
            <div class="timeline-row {% if not has_st %}is-empty-slot{% endif %}" 
                 data-time="{{ slot_time }}"
                 style="display: flex; flex-wrap: wrap; align-items: center; background: {% if has_st %}#fff{% else %}#f8fafc{% endif %}; border: 1px solid {% if has_st %}#bbf7d0{% else %}#e2e8f0{% endif %}; border-left: 5px solid {% if has_st %}#22c55e{% else %}#cbd5e1{% endif %}; border-radius: 6px; padding: 10px 12px; gap: 10px;">
                
                <!-- 時間欄位 -->
                <div style="min-width: 110px; font-weight: bold; font-size: 14.5px; color: #1e293b;">
                    ⏰ {{ slot_time }}
                    <div style="font-size: 11px; color: #64748b; font-weight: normal;">預約：{{ st_list|length }} 人</div>
                </div>

                <!-- 學生清單 -->
                <div style="flex: 1; display: flex; flex-wrap: wrap; gap: 6px; align-items: center;">
                    {% if has_st %}
                        {% for st in st_list %}
                        <div style="display: inline-flex; align-items: center; gap: 6px; background: #f1f5f9; border: 1px solid #cbd5e1; padding: 4px 8px; border-radius: 20px; font-size: 12.5px;">
                            <span style="font-weight: bold; color: #0f172a;">{{ st.student_id }} {{ st.name }}</span>
                            <span style="font-size: 10.5px; color: #475569; background: #e2e8f0; padding: 1px 5px; border-radius: 8px;">
                                {% if st.priority == 1 %}第1次檢查{% elif st.priority == 2 %}第2次檢查{% else %}離宿檢查{% endif %}
                            </span>
                            <span style="font-size: 11px; color: #d97706;">{{ st.job }}</span>
                            <select class="status-select {% if st.status == '合格' %}status-passed{% elif st.status == '待複檢' %}status-recheck{% else %}status-pending{% endif %}" 
                                    style="padding: 1px 4px; font-size: 11px;"
                                    onchange="updateStudentStatus('{{ st.student_id }}', this.value)">
                                <option value="未檢查" {% if st.status == '未檢查' %}selected{% endif %}>⏳ 未檢查</option>
                                <option value="合格" {% if st.status == '合格' %}selected{% endif %}>✅ 合格</option>
                                <option value="待複檢" {% if st.status == '待複檢' %}selected{% endif %}>⚠️ 待複檢</option>
                            </select>
                        </div>
                        {% endfor %}
                    {% else %}
                        <span style="color: #94a3b8; font-size: 12.5px;">尚無預約</span>
                    {% endif %}
                </div>
            </div>
        {% endfor %}
    </div>
</div>

<!-- ⚙️ 時段配置面板 -->
<div class="card">
    <h3>⚙️ 時段配置面板 ({{ session['admin_area'] }})</h3>
    
    <!-- 新增單一時段 -->
    <div style="margin-bottom: 12px; background: #f8fafc; padding: 12px; border-radius: 8px; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; border: 1px solid #e2e8f0;">
        <label style="white-space: nowrap;">➕ 單一時段：</label>
        <input type="date" id="newDateInput" required>
        
        <select id="newHourInput">
            {% for h in range(7, 23) %}
                {% set h_str = "%02d" | format(h) %}
                <option value="{{ h_str }}">{{ h_str }} 點</option>
            {% endfor %}
        </select>
        <select id="newMinuteInput">
            <option value="00">00 分</option>
            <option value="15">15 分</option>
            <option value="30">30 分</option>
            <option value="45">45 分</option>
        </select>
        
        <label style="white-space: nowrap;">上限：</label>
        <input type="number" id="maxLimit" value="3" style="width: 54px; text-align:center;">
        <button class="btn btn-green" onclick="addSlot()">新增</button>
    </div>

    <!-- 批量產生時段 -->
    <div style="background: #eef7ed; border: 1px solid #c3e6cb; padding: 12px; border-radius: 8px; margin-bottom: 12px;">
        <h4 style="margin-top: 0; margin-bottom: 8px; color: #1e5631; font-size: 14px;">🤖 智慧批量自動產生時段</h4>
        <div style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center;">
            <div style="display: flex; align-items: center; gap: 4px; flex-wrap: wrap;">
                <label style="white-space: nowrap;">日期：</label>
                <input type="date" id="batch_date">
                <span style="font-size: 13px; color: #334155;">到</span>
                <input type="date" id="batch_end_date">
            </div>

            <div style="display: flex; align-items: center; gap: 4px; flex-wrap: wrap;">
                <label style="white-space: nowrap;">開始：</label>
                <select id="batch_start_hour">
                    {% for h in range(7, 23) %}
                        {% set h_str = "%02d" | format(h) %}
                        <option value="{{ h_str }}" {% if h_str == '10' %}selected{% endif %}>{{ h_str }} 點</option>
                    {% endfor %}
                </select>
                <select id="batch_start_minute">
                    <option value="00" selected>00 分</option>
                    <option value="15">15 分</option>
                    <option value="30">30 分</option>
                    <option value="45">45 分</option>
                </select>
            </div>

            <div style="display: flex; align-items: center; gap: 4px; flex-wrap: wrap;">
                <label style="white-space: nowrap;">結束：</label>
                <select id="batch_end_hour">
                    {% for h in range(7, 23) %}
                        {% set h_str = "%02d" | format(h) %}
                        <option value="{{ h_str }}" {% if h_str == '21' %}selected{% endif %}>{{ h_str }} 點</option>
                    {% endfor %}
                </select>
                <select id="batch_end_minute">
                    <option value="00" selected>00 分</option>
                    <option value="15">15 分</option>
                    <option value="30">30 分</option>
                    <option value="45">45 分</option>
                </select>
            </div>

            <div style="display: flex; align-items: center; gap: 4px;">
                <label style="white-space: nowrap;">間隔：</label>
                <select id="batch_interval">
                    <option value="15">15分</option>
                    <option value="30" selected>30分</option>
                    <option value="45">45分</option>
                    <option value="60">60分</option>
                </select>
            </div>
            <div style="display: flex; align-items: center; gap: 4px;">
                <label style="white-space: nowrap;">上限：</label>
                <input type="number" id="batch_limit" value="3" min="1" style="width: 50px; text-align:center;">
            </div>
            <button class="btn btn-green batch-submit-btn" onclick="submitBatchSlots()" style="background: #218838; margin-left: auto;">
                ⚡ 批量上架
            </button>
        </div>
    </div>

    <!-- 批量刪除控制列 -->
    <div style="margin-bottom: 8px; display: flex; flex-wrap: wrap; align-items: center; gap: 8px;">
        <button class="btn btn-red" onclick="deleteSelectedSlots()" style="background: #e74c3c;">
            🗑️ 刪除選取時段
        </button>
        <span style="color: #64748b; font-size: 12px; line-height: 1.4;">（可勾選批量刪除；切換日期時會保留已勾選項目）</span>
    </div>

    <!-- 日期快速篩選標籤列（單排橫向滑動） -->
    <div id="slot_config_date_tabs" style="display: flex; flex-wrap: nowrap; gap: 6px; overflow-x: auto; -webkit-overflow-scrolling: touch; padding-bottom: 6px; margin-bottom: 10px;"></div>
    
    <!-- 時段列表加上橫向滑動包裹容器 -->
    <div class="table-responsive">
        <table class="slot-config-table" style="min-width: 550px;">
            <thead>
                <tr>
                    <th style="width: 40px; text-align: center;">
                        <input type="checkbox" id="selectAllCheckbox" onchange="toggleSelectAll(this)" class="chk-box">
                    </th>
                    <th>開放時段</th>
                    <th>預約 / 名額上限</th>
                    <th>區域</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
                {% for row in slots_data %}
                    {% set row_area = row[2] if row[2] is string else row[3] %}
                    {% set row_time = row[0] if row[0] is string else row[1] %}
                    {% set row_limit = row[1] if row[1] is integer else row[2] %}
                    
                    {% if row_area == session['admin_area'] %}
                    <tr class="slot-config-row" data-slot-time="{{ row_time }}">
                        <td style="text-align: center;">
                            <input type="checkbox" name="slot_select" value="{{ row_time }}" class="chk-box">
                        </td>
                        <td><b>{{ row_time }}</b></td>
                        <td>
                            {% set key = session['admin_area'] ~ '_' ~ row_time %}
                            <div class="slot-edit-box">
                                <b>{{ slot_counts[key] if key in slot_counts else 0 }}</b> / 
                                <input type="number" id="limit_{{ loop.index }}" value="{{ row_limit }}" min="1" style="width: 45px; padding: 2px 4px; text-align: center;"> 人
                                <button class="btn btn-green" onclick="updateSlotLimit('{{ row_time }}', 'limit_{{ loop.index }}')" style="padding: 3px 8px; font-size: 11px;">儲存</button>
                            </div>
                        </td>
                        <td><span style="color: #1890ff; font-weight: bold;">{{ row_area }}</span></td>
                        <td>
                            <button class="btn btn-red" onclick="deleteSlot('{{ row_time }}')" style="padding: 3px 8px; font-size: 11px;">刪除</button>
                        </td>
                    </tr>
                    {% endif %}
                {% else %}
                <tr><td colspan="5" style="text-align: center; color: #94a3b8; padding: 15px;">尚無設定時段</td></tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
</div>

<!-- 📋 學生預約名冊總覽 -->
<div class="card">
    <h3>📋 學生預約名冊總覽 ({{ session['admin_area'] }})</h3>
    <div class="records-action-bar" style="margin-bottom: 10px; display: flex; flex-wrap: wrap; gap: 8px; align-items: center;">
        <button class="btn btn-red" onclick="clearDatabase()" style="font-size:12.5px;">💥 清空本區預約</button>
        <a href="/admin/export/redirect" target="_blank" class="btn btn-sheets" style="font-size:12.5px;">
            📊 檢視 Google 試算表
        </a>
    </div>
    
    <!-- 學生名冊加上橫向滑動包裹容器 -->
    <div class="table-responsive">
        <table>
            <thead>
                <tr>
                    <th style="width: 45px;">ID</th>
                    <th style="width: 175px;">操作</th>
                    <th style="width: 85px;">房號床位</th>
                    <th style="width: 80px;">姓名</th>
                    <th style="width: 120px; color: #d63031;">負責空間</th>
                    <th style="min-width: 100px;">第1次檢查</th>
                    <th style="min-width: 100px;">第2次檢查</th>
                    <th style="min-width: 100px;">離宿檢查</th>
                    <th style="min-width: 120px;">學生備註</th>
                    <th style="width: 140px; color: #1d4ed8;">幹部備註</th>
                </tr>
            </thead>
            <tbody>
                {% for row in records %}
                <tr>
                    <td>{{ row['id'] }}</td>
                    <td>
                        <div style="display: inline-flex; align-items: center; gap: 4px; flex-wrap: nowrap;">
                            <select class="status-select {% if row['status'] == '合格' %}status-passed{% elif row['status'] == '待複檢' %}status-recheck{% else %}status-pending{% endif %}" 
                                    onchange="updateStudentStatus('{{ row['student_id'] }}', this.value)">
                                <option value="未檢查" {% if row['status'] == '未檢查' %}selected{% endif %}>⏳ 未檢查</option>
                                <option value="合格" {% if row['status'] == '合格' %}selected{% endif %}>✅ 合格</option>
                                <option value="待複檢" {% if row['status'] == '待複檢' %}selected{% endif %}>⚠️ 待複檢</option>
                            </select>
                            <button class="btn" data-student-id="{{ row['student_id'] }}" data-name="{{ row['name'] }}" data-t1="{{ row['time1'] }}" data-t2="{{ row['time2'] }}" data-t3="{{ row['time3'] }}" data-admin-note="{{ row['admin_note'] }}" onclick="openEditTimeModalFromBtn(this)" style="background: #3b82f6; color: white; padding: 4px 7px; font-size: 11.5px;">✏️ 編輯</button>
                            <button class="btn btn-red" onclick="deleteStudent('{{ row['student_id'] }}', '{{ row['name'] }}')" style="padding: 4px 7px; font-size: 11.5px;">刪除</button>
                        </div>
                    </td>
                    <td><b>{{ row['student_id'] }}</b></td>
                    <td>{{ row['name'] }}</td>
                    <td style="color: #d63031; font-weight: bold;">{{ row['job'] }}</td>
                    <td style="background: #f8fafc;">{{ row['time1'] }}</td>
                    <td style="background: #f8fafc;">{{ row['time2'] }}</td>
                    <td style="background: #f8fafc;">{{ row['time3'] }}</td>
                    <td style="color:#64748b; font-size: 12.5px; max-width: 160px; white-space: normal;">{{ row['note'] }}</td>
                    <td style="color:#1e3a8a; font-size: 12.5px; max-width: 180px; white-space: normal; background: #eff6ff;">{{ row['admin_note'] }}</td>
                </tr>
                {% else %}
                <tr><td colspan="10" style="text-align: center; color: #94a3b8; padding: 25px;">目前尚無預約紀錄</td></tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
</div>

<!-- ✏️ 更改預約時間與備註置中彈窗 -->
<div id="editTimeModal" style="display: none; position: fixed; inset: 0; background: rgba(15, 23, 42, 0.55); z-index: 9999; align-items: center; justify-content: center; padding: 16px;">
    <div style="background: #fff; width: 100%; max-width: 400px; border-radius: 12px; padding: 18px; box-shadow: 0 10px 25px rgba(0,0,0,0.2);">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #e2e8f0; padding-bottom: 10px; margin-bottom: 14px;">
            <h3 id="editModalTitle" style="margin: 0; font-size: 16px; color: #1e293b;">✏️ 編輯時間與備註</h3>
            <button type="button" onclick="closeEditTimeModal()" style="background: none; border: none; font-size: 20px; cursor: pointer; color: #64748b;">✕</button>
        </div>

        <input type="hidden" id="editModalStudentId">

        <div style="display: flex; flex-direction: column; gap: 12px;">
            <div style="background: #f8fafc; padding: 10px; border-radius: 8px; border: 1px solid #e2e8f0;">
                <div style="font-weight: bold; font-size: 13px; color: #334155; margin-bottom: 6px;">1️⃣ 第1次檢查</div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
                    <select id="edit_d1" onchange="syncModalTimeOptions(1)"></select>
                    <select id="edit_t1"></select>
                </div>
            </div>

            <div style="background: #f8fafc; padding: 10px; border-radius: 8px; border: 1px solid #e2e8f0;">
                <div style="font-weight: bold; font-size: 13px; color: #334155; margin-bottom: 6px;">2️⃣ 第2次檢查</div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
                    <select id="edit_d2" onchange="syncModalTimeOptions(2)"></select>
                    <select id="edit_t2"></select>
                </div>
            </div>

            <div style="background: #f8fafc; padding: 10px; border-radius: 8px; border: 1px solid #e2e8f0;">
                <div style="font-weight: bold; font-size: 13px; color: #334155; margin-bottom: 6px;">3️⃣ 離宿檢查</div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
                    <select id="edit_d3" onchange="syncModalTimeOptions(3)"></select>
                    <select id="edit_t3"></select>
                </div>
            </div>

            <div style="background: #eff6ff; padding: 10px; border-radius: 8px; border: 1px solid #bfdbfe;">
                <div style="font-weight: bold; font-size: 13px; color: #1e3a8a; margin-bottom: 6px;">📝 幹部備註</div>
                <textarea id="editAdminNoteInput" rows="2" style="width: 100%; padding: 6px 8px; border: 1px solid #93c5fd; border-radius: 6px; font-size: 13px; font-family: inherit;"></textarea>
            </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1.6fr; gap: 8px; margin-top: 16px;">
            <button type="button" class="btn" onclick="closeEditTimeModal()" style="background: #e2e8f0; color: #334155; padding: 10px;">取消</button>
            <button type="button" class="btn btn-green" onclick="submitEditTimeModal()" style="padding: 10px; font-size: 14px;">💾 儲存變更</button>
        </div>
    </div>
</div>

<!-- ⏳ 處理中遮罩 -->
<div id="loadingOverlay" style="display: none; position: fixed; inset: 0; background: rgba(15, 23, 42, 0.45); z-index: 10000; align-items: center; justify-content: center; padding: 16px;">
    <div style="background: #ffffff; padding: 18px 24px; border-radius: 12px; box-shadow: 0 10px 25px rgba(0,0,0,0.2); display: flex; align-items: center; gap: 12px; max-width: 300px;">
        <div style="width: 22px; height: 22px; border: 3px solid #cbd5e1; border-top-color: #2563eb; border-radius: 50%; animation: spinLoading 0.8s linear infinite; flex-shrink: 0;"></div>
        <div id="loadingText" style="font-size: 14px; font-weight: bold; color: #1e293b;">稍等一下，處理中...</div>
    </div>
</div>

<script>
    function showLoading(msg = "稍等一下，處理中...") {
        const overlay = document.getElementById("loadingOverlay");
        const textEl = document.getElementById("loadingText");
        if (textEl) textEl.innerText = msg;
        if (overlay) overlay.style.display = "flex";
    }

    function hideLoading() {
        const overlay = document.getElementById("loadingOverlay");
        if (overlay) overlay.style.display = "none";
    }

    function updateStudentStatus(student_id, new_status, isRetry = false) {
        showLoading("稍等一下，正在更新狀態...");
        fetch("/admin/update_status", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ student_id: student_id, status: new_status })
        })
        .then(async res => {
            const text = await res.text();
            try {
                return JSON.parse(text);
            } catch {
                throw new Error(`伺服器回應異常（HTTP ${res.status}），請重新登入後台再試`);
            }
        })
        .then(data => {
            if (data.status === "success") {
                window.location.reload();
            } else {
                hideLoading();
                alert("❌ 更新失敗：" + data.message);
            }
        })
        .catch(err => {
            if (!isRetry) {
                setTimeout(() => updateStudentStatus(student_id, new_status, true), 800);
                return;
            }
            hideLoading();
            alert("❌ 狀態更新失敗：" + err.message);
        });
    }

    const ALL_AREA_SLOTS = [
        {% for s in slots_data %}
            {% set s_time = s[0] if s[0] is string else s[1] %}
            {% set s_area = s[2] if s[2] is string else s[3] %}
            {% if s_area == session['admin_area'] %}
                "{{ s_time }}",
            {% endif %}
        {% endfor %}
    ];

    function getGroupedSlots(extraSlots = []) {
        const merged = [...ALL_AREA_SLOTS];
        extraSlots.forEach(s => {
            if (s && !merged.includes(s)) merged.push(s);
        });
        const map = new Map();
        merged.forEach(full => {
            const parts = full.trim().split(" ");
            if (parts.length < 2) return;
            const d = parts[0];
            const clock = parts[1];
            if (!map.has(d)) map.set(d, []);
            if (!map.get(d).includes(clock)) map.get(d).push(clock);
        });
        return map;
    }

    let currentGroupedSlots = new Map();

    function openEditTimeModalFromBtn(btn) {
        openEditTimeModal(
            btn.getAttribute("data-student-id"),
            btn.getAttribute("data-name"),
            btn.getAttribute("data-t1"),
            btn.getAttribute("data-t2"),
            btn.getAttribute("data-t3"),
            btn.getAttribute("data-admin-note") || ""
        );
    }

    function openEditTimeModal(studentId, name, t1, t2, t3, adminNote = "") {
        document.getElementById("editModalStudentId").value = studentId;
        document.getElementById("editModalTitle").innerText = `✏️ 編輯時間與備註 — ${studentId} ${name}`;
        document.getElementById("editAdminNoteInput").value = adminNote;
        currentGroupedSlots = getGroupedSlots([t1, t2, t3]);

        [t1, t2, t3].forEach((val, idx) => {
            const num = idx + 1;
            const dateSel = document.getElementById(`edit_d${num}`);
            const parts = (val || "").trim().split(" ");
            const curDate = parts[0] || "";
            const curClock = parts[1] || "";

            dateSel.innerHTML = "";
            currentGroupedSlots.forEach((_, d) => {
                const opt = document.createElement("option");
                opt.value = d;
                opt.innerText = d;
                if (d === curDate) opt.selected = true;
                dateSel.appendChild(opt);
            });

            syncModalTimeOptions(num, curClock);
        });

        document.getElementById("editTimeModal").style.display = "flex";
    }

    function syncModalTimeOptions(num, preferredClock = "") {
        const selectedDate = document.getElementById(`edit_d${num}`).value;
        const timeSel = document.getElementById(`edit_t${num}`);
        const clocks = currentGroupedSlots.get(selectedDate) || [];

        timeSel.innerHTML = "";
        clocks.forEach(c => {
            const opt = document.createElement("option");
            opt.value = c;
            opt.innerText = c;
            if (c === preferredClock) opt.selected = true;
            timeSel.appendChild(opt);
        });
    }

    function closeEditTimeModal() {
        document.getElementById("editTimeModal").style.display = "none";
    }

    function submitEditTimeModal() {
        const student_id = document.getElementById("editModalStudentId").value;
        const time1 = `${document.getElementById("edit_d1").value} ${document.getElementById("edit_t1").value}`;
        const time2 = `${document.getElementById("edit_d2").value} ${document.getElementById("edit_t2").value}`;
        const time3 = `${document.getElementById("edit_d3").value} ${document.getElementById("edit_t3").value}`;
        const admin_note = document.getElementById("editAdminNoteInput").value;

        showLoading("稍等一下，正在儲存變更...");
        fetch("/admin/update_student_times", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ student_id, time1, time2, time3, admin_note })
        })
        .then(res => res.json())
        .then(data => {
            hideLoading();
            alert(data.message);
            if (data.status === "success") {
                showLoading("稍等一下，正在重新整理...");
                window.location.reload();
            }
        })
        .catch(() => {
            hideLoading();
            alert("❌ 連線失敗，請稍後再試！");
        });
    }

    function updateSlotLimit(time_str, input_id) {
        const new_limit = document.getElementById(input_id).value;
        if (!new_limit || parseInt(new_limit, 10) < 1) {
            alert("❌ 名額上限必須至少為 1 人！");
            return;
        }

        showLoading("稍等一下，正在更新名額...");
        fetch("/admin/update_slot_limit", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ time_str: time_str, max_limit: parseInt(new_limit, 10) })
        })
        .then(res => res.json())
        .then(data => {
            hideLoading();
            alert(data.message);
            if (data.status === "success") {
                showLoading("稍等一下，正在重新整理...");
                window.location.reload();
            }
        })
        .catch(() => {
            hideLoading();
            alert("連線失敗，請檢查網路！");
        });
    }

    function saveAnnouncement() {
        const content = document.getElementById("announcementInput").value;
        showLoading("稍等一下，正在儲存公告...");
        fetch("/admin/update_announcement", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ content: content })
        })
        .then(res => res.json())
        .then(data => {
            hideLoading();
            alert(data.message);
        })
        .catch(err => {
            hideLoading();
            alert("儲存失敗：" + err);
        });
    }

    function addSlot() {
        const dateVal = document.getElementById("newDateInput").value; 
        const hourVal = document.getElementById("newHourInput").value; 
        const minuteVal = document.getElementById("newMinuteInput").value; 
        const max_limit = document.getElementById("maxLimit").value;
        if (!dateVal) { alert("❌ 請選擇日期！"); return; }
        
        const dateParts = dateVal.split("-");
        const time_str = `${parseInt(dateParts[1], 10)}/${parseInt(dateParts[2], 10)} ${hourVal}:${minuteVal}`;
        
        showLoading("稍等一下，正在新增時段...");
        fetch("/admin/add_slot", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ time_str, max_limit })
        })
        .then(res => res.json())
        .then(data => {
            hideLoading();
            alert(data.message);
            showLoading("稍等一下，正在重新整理...");
            window.location.reload();
        })
        .catch(() => {
            hideLoading();
            alert("❌ 連線失敗，請稍後再試！");
        });
    }

    function submitBatchSlots() {
        const start_date = document.getElementById('batch_date').value;
        const end_date = document.getElementById('batch_end_date').value || start_date;
        const start_hour = document.getElementById('batch_start_hour').value;
        const start_minute = document.getElementById('batch_start_minute').value;
        const end_hour = document.getElementById('batch_end_hour').value;
        const end_minute = document.getElementById('batch_end_minute').value;
        const interval = document.getElementById('batch_interval').value;
        const max_limit = document.getElementById('batch_limit').value;

        if (!start_date) {
            alert('❌ 請選擇開始日期！');
            return;
        }

        if (end_date < start_date) {
            alert('❌ 結束日期不能早於開始日期！');
            return;
        }

        const start_time = `${start_hour}:${start_minute}`;
        const end_time = `${end_hour}:${end_minute}`;
        const dateLabel = (end_date !== start_date) ? `${start_date} 至 ${end_date}` : start_date;

        if (!confirm(`確定要為目前分區於 ${dateLabel} 自動批量產生 ${start_time} 至 ${end_time}，每 ${interval} 分鐘一個開放時段嗎？`)) {
            return;
        }

        showLoading("稍等一下，正在批量產生時段...");
        fetch('/admin/batch_add_slots', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                start_date: start_date,
                end_date: end_date,
                start_time: start_time,
                end_time: end_time,
                interval: parseInt(interval, 10),
                max_limit: parseInt(max_limit, 10)
            })
        })
        .then(res => res.json())
        .then(data => {
            hideLoading();
            alert(data.message);
            if (data.status === 'success') {
                showLoading("稍等一下，正在重新整理...");
                window.location.reload(); 
            }
        })
        .catch(() => {
            hideLoading();
            alert('系統發生連線錯誤！');
        });
    }

    function toggleSelectAll(master) {
        const rows = document.querySelectorAll('.slot-config-row');
        rows.forEach(row => {
            if (row.style.display !== 'none') {
                const cb = row.querySelector('input[name="slot_select"]');
                if (cb) cb.checked = master.checked;
            }
        });
    }

    function deleteSelectedSlots() {
        const checkboxes = document.getElementsByName('slot_select');
        const selectedTimes = [];
        for (let i = 0; i < checkboxes.length; i++) {
            if (checkboxes[i].checked) {
                selectedTimes.push(checkboxes[i].value);
            }
        }
        if (selectedTimes.length === 0) {
            alert('❌ 請先勾選您想要刪除的時間段！');
            return;
        }
        if (!confirm(`⚠️ 確定要一鍵刪除這 ${selectedTimes.length} 個選取的開放時段嗎？`)) return;

        showLoading("稍等一下，正在刪除選取時段...");
        fetch('/admin/delete_slots_batch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ times: selectedTimes })
        })
        .then(res => res.json())
        .then(data => {
            hideLoading();
            alert(data.message);
            if (data.status === 'success') {
                showLoading("稍等一下，正在重新整理...");
                window.location.reload();
            }
        })
        .catch(() => {
            hideLoading();
            alert('一鍵刪除時發生連線錯誤！');
        });
    }

    function deleteSlot(time_str) {
        if(!confirm(`確定要刪除【${time_str}】此時段嗎？`)) return;
        showLoading("稍等一下，正在刪除時段...");
        fetch("/admin/delete_slot", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ time_str })
        })
        .then(res => res.json())
        .then(data => {
            hideLoading();
            alert(data.message);
            showLoading("稍等一下，正在重新整理...");
            window.location.reload();
        })
        .catch(() => {
            hideLoading();
            alert("❌ 連線失敗，請稍後再試！");
        });
    }

    function deleteStudent(student_id, name) {
        if(!confirm(`確定要刪除【${student_id} ${name}】同學的預約紀錄嗎？`)) return;
        showLoading("稍等一下，正在刪除紀錄...");
        fetch("/admin/delete_student", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ student_id: student_id })
        })
        .then(res => res.json())
        .then(data => {
            hideLoading();
            alert(data.message);
            if(data.status === "success") {
                showLoading("稍等一下，正在重新整理...");
                window.location.reload();
            }
        })
        .catch(() => {
            hideLoading();
            alert("❌ 連線失敗，請稍後再試！");
        });
    }

    function clearDatabase() {
        if(!confirm("⚠️ 確定要全數清空目前分區的所有學生登記紀錄嗎？此操作無法復原！")) return;
        showLoading("稍等一下，正在清空預約紀錄...");
        fetch("/admin/clear", { method: "POST" })
        .then(res => res.json())
        .then(data => {
            hideLoading();
            alert(data.message);
            showLoading("稍等一下，正在重新整理...");
            window.location.reload();
        })
        .catch(() => {
            hideLoading();
            alert("❌ 連線失敗，請稍後再試！");
        });
    }

    let currentSelectedDate = "";

    function initAdminScheduleTabs() {
        const tabsContainer = document.getElementById("admin_date_tabs");
        const scheduleContainer = document.getElementById("admin_schedule_container");
        if (!tabsContainer || !scheduleContainer) return;

        tabsContainer.innerHTML = "";

        const oldEmptyMsg = document.getElementById("noBookedDatesMsg");
        if (oldEmptyMsg) oldEmptyMsg.remove();

        const toggleEl = document.getElementById("toggleEmptySlots");
        const hideEmpty = toggleEl ? toggleEl.checked : true;

        const rows = document.querySelectorAll(".timeline-row");
        const dateMap = new Map();

        rows.forEach(r => {
            const fullTime = r.getAttribute("data-time");
            if (fullTime && fullTime.includes(" ")) {
                const d = fullTime.split(" ")[0];
                const isEmptySlot = r.classList.contains("is-empty-slot");
                r.setAttribute("data-date", d);

                if (!dateMap.has(d)) {
                    dateMap.set(d, false);
                }
                if (!isEmptySlot) {
                    dateMap.set(d, true);
                }
            }
        });

        const visibleDates = [];
        dateMap.forEach((hasBooking, d) => {
            if (!hideEmpty || hasBooking) {
                visibleDates.push(d);
            }
        });

        if (visibleDates.length === 0) {
            currentSelectedDate = "";
            rows.forEach(r => r.style.display = "none");

            const emptyMsg = document.createElement("div");
            emptyMsg.id = "noBookedDatesMsg";
            emptyMsg.style.cssText = "color: #94a3b8; font-size: 13px; padding: 14px; text-align: center; background: #f8fafc; border-radius: 6px; border: 1px dashed #cbd5e1;";
            emptyMsg.innerText = hideEmpty ? "目前沒有有人預約的日期與時段" : "目前尚無設定時段";
            scheduleContainer.appendChild(emptyMsg);
            return;
        }

        if (!visibleDates.includes(currentSelectedDate)) {
            currentSelectedDate = visibleDates[0];
        }

        visibleDates.forEach((d) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.innerText = d;
            btn.className = "date-tab-btn";
            const isSelected = (d === currentSelectedDate);
            btn.style.cssText = isSelected
                ? "flex-shrink: 0; padding: 5px 12px; border: 1px solid #2563eb; border-radius: 16px; background: #3b82f6; color: #fff; cursor: pointer; font-weight: bold; font-size: 12.5px; white-space: nowrap;"
                : "flex-shrink: 0; padding: 5px 12px; border: 1px solid #cbd5e1; border-radius: 16px; background: #fff; color: #000; cursor: pointer; font-weight: bold; font-size: 12.5px; white-space: nowrap;";

            btn.onclick = function() {
                currentSelectedDate = d;
                initAdminScheduleTabs();
            };

            tabsContainer.appendChild(btn);
        });

        filterScheduleView();
    }

    function filterScheduleView() {
        const toggleEl = document.getElementById("toggleEmptySlots");
        const hideEmpty = toggleEl ? toggleEl.checked : true;
        const rows = document.querySelectorAll(".timeline-row");

        if (!currentSelectedDate) {
            rows.forEach(r => r.style.display = "none");
            return;
        }

        rows.forEach(r => {
            const rowDate = r.getAttribute("data-date");
            const isEmpty = r.classList.contains("is-empty-slot");

            if (rowDate !== currentSelectedDate) {
                r.style.display = "none";
            } else if (hideEmpty && isEmpty) {
                r.style.display = "none";
            } else {
                r.style.display = "flex";
            }
        });
    }

    let selectedSlotConfigDate = "";
    let slotConfigTabsInitialized = false;

    function initSlotConfigTabs() {
        const tabsBox = document.getElementById("slot_config_date_tabs");
        const rows = document.querySelectorAll(".slot-config-row");
        if (!tabsBox || rows.length === 0) return;

        const dates = [];
        rows.forEach(row => {
            const fullTime = row.getAttribute("data-slot-time") || "";
            const datePart = fullTime.split(" ")[0];
            if (datePart) {
                row.setAttribute("data-slot-date", datePart);
                if (!dates.includes(datePart)) dates.push(datePart);
            }
        });

        if (!slotConfigTabsInitialized && dates.length > 0) {
            selectedSlotConfigDate = dates[0];
            slotConfigTabsInitialized = true;
        }

        tabsBox.innerHTML = "";

        const makeBtn = (label, value) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.innerText = label;
            const active = (selectedSlotConfigDate === value);
            btn.style.cssText = active
                ? "flex-shrink: 0; padding: 5px 12px; border: 1px solid #2563eb; border-radius: 14px; background: #3b82f6; color: #fff; cursor: pointer; font-weight: bold; font-size: 12px; white-space: nowrap;"
                : "flex-shrink: 0; padding: 5px 12px; border: 1px solid #cbd5e1; border-radius: 14px; background: #fff; color: #334155; cursor: pointer; font-weight: bold; font-size: 12px; white-space: nowrap;";
            btn.onclick = () => {
                selectedSlotConfigDate = value;
                const masterCb = document.getElementById("selectAllCheckbox");
                if (masterCb) masterCb.checked = false;
                initSlotConfigTabs();
            };
            return btn;
        };

        tabsBox.appendChild(makeBtn("全部", "ALL"));
        dates.forEach(d => tabsBox.appendChild(makeBtn(d, d)));

        rows.forEach(row => {
            const d = row.getAttribute("data-slot-date");
            row.style.display = (selectedSlotConfigDate === "ALL" || d === selectedSlotConfigDate) ? "" : "none";
        });
    }

    window.addEventListener("DOMContentLoaded", function() {
        initAdminScheduleTabs();
        initSlotConfigTabs();
    });
</script>
</body>
</html>