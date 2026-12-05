"""Hand-written detail diagrams for docs/blocks/, drawn by blockdraw.py like the block views.

Each entry of DETAILS returns a list of panels stacked top to bottom. A detail is attached to a
module page through "details" in blocks_notes.py. Every statement here was read from the RTL at
the pinned commit; the source lines are given in the comment above each diagram, and the module
documents in docs/modules/ give the same facts with permalinks.
"""
from blockdraw import Panel

PACK = {"elk.algorithm": "rectpacking", "elk.hierarchyHandling": "SEPARATE_CHILDREN",
        "elk.aspectRatio": "4", "elk.spacing.nodeNode": "16"}   # boxes side by side, no edges


# --- packetizer -----------------------------------------------------------------------------
# packetizer_top.sv L177-L185 (states), L264-L267 (tuser), L344-L370 (row counter), L390-L397,
# L406-L468 (FSM), L556-L586 (bypass VP), L590-L592 (RAM address); packetizer.sv L69-L134 (RAMs),
# L146-L179 (history), L193-L226 (sort), L213-L217 (cycle select), L237-L277 (VP write);
# packetizer_static.sv L57-L250; docs/modules/packetizer.md §2-§5, §8.
def packetizer_prog():
    modes = Panel("1. 三種模式：合成參數 PACKETIZER_ENABLE 決定有哪條路，執行時 beat 的 tuser[0] 決定這拍走哪條", strict=True)
    modes.node("in", "SIF RX beat", ["~tuser[0] = bypass beat", "~tuser[1] = line 結束", "~tuser[3:2] = VP 編號"], kind="port")
    modes.node("top", "packetizer_top", ["輸入接收・排程 FSM", "pack_ctrl[28] = 0 → 強制 tuser[0] = 1", "（整個串流都當 bypass beat）"], kind="logic")
    modes.node("m0", "PACKETIZER_ENABLE = 0：bypass", ["沒有排序網路與設定 RAM", "beat 原樣寫進 VP 0", "duplicate = 1 → 同時寫進每個 VP"], kind="state", align="left")
    modes.node("m1", "= 1：programmable（packetizer）", ["設定 RAM 決定每拍怎麼重排（下面第 2 圖）", "tuser[0] = 1 的 beat：不重排，寫 VP 0", "VP 由 VP RAM 或 tuser[3:2] 選"], kind="state", align="left")
    modes.node("m2", "= 2：static（packetizer_static）", ["合成時寫死的 pattern（Csi10、Csi12 …）", "pack_scratch[5:0] 選 pattern ID", "只寫 VP 0；duplicate → 每個 VP"], kind="state", align="left")
    modes.node("vp", "virtual_port × VP_COUNT", ["累積成 HIF 寬度", "dual-clock FIFO（SIF → HIF）"], kind="hier")
    modes.node("out", "o_axis_*[VP] → dp_pkt_top", kind="port")
    modes.edge("in", "top", "axis")
    for m in ("m0", "m1", "m2"):
        modes.edge("top", m, "pack_din / pack_dvalid")
        modes.edge(m, "vp", "din・{select, commit}")
    modes.edge("vp", "out", "axis × VP")

    prog = Panel("2. programmable 資料路徑：同一個列號同時查 SORT / CLEAR / VP 三組 RAM", strict=True)
    prog.node("ctrl", "pack_ctrl（APB 0x0C）", ["[28] enable　[27:24] latency", "[23:20] max_addr　[17] duplicate", "[16] pad_enable　[15:0] ld_arr"], kind="note", align="left", col=0)
    prog.node("fsm", "排程 FSM ＋ 列計數", ["列號 0 → max_addr 循環", "ld_shift[0] = ld_arr 的目前位元", "1：這列讀一個新 beat", "0：不讀，用歷史產生輸出", "（pack_stall：歷史不前移）"], kind="logic", col=0)
    prog.node("beat", "SIF beat", ["DIN_WIDTH"], kind="port", col=1)
    prog.node("hist", "輸入歷史 din_pipe", ["NUM_CYCLES 拍的移位暫存器", "WAIT 狀態先累積 latency 拍"], kind="inst", col=2)
    prog.node("sortram", "SORT RAM", ["每個歷史拍一組交換位元", "讀目前列號（隨資料前進）"], kind="state", col=3, align="left")
    prog.node("sort", "sort_inst × NUM_CYCLES", ["odd_even_gen", "每個交換點由 1 bit 控制 → 任意置換", "每 3 級一級暫存器"], kind="hier", col=3)
    prog.node("clrram", "CLEAR RAM（cycle select）", ["每個 SORT_RESOLUTION 單位一個值", "列號延遲 PACK_PIPE_COUNT 拍"], kind="state", col=4, align="left")
    prog.node("csel", "cycle select", ["輸出單位 ← 第 (cycle_sel − 1) 拍的排序結果", "cycle_sel = 0 → 輸出 0", "bypass beat 取第 0 拍"], kind="inst", col=4)
    prog.node("vpram", "VP RAM", ["每個 VP 一組 {select, commit}", "列號延遲 PACK_PIPE_COUNT 拍"], kind="state", col=5, align="left")
    prog.node("vpw", "VP 寫入", ["commit = 1 → 寫進這個 VP", "取 din[select × VP_SIZE +: VP_SIZE]", "duplicate → 每個 VP {0, 1}"], kind="inst", col=5)
    prog.node("vp", "vp_inst × VP_COUNT", ["virtual_port"], kind="hier", col=6)
    prog.edge("ctrl", "fsm", "ld_arr・max_addr・latency", "ctrl", out="SOUTH", into="NORTH")
    prog.edge("beat", "hist", "axis")
    prog.edge("fsm", "hist", "讀／不讀（ld_shift[0]）", "ctrl")
    prog.edge("hist", "sort", "NUM_CYCLES × DIN_WIDTH")
    prog.edge("sort", "csel", "排序後的歷史")
    prog.edge("csel", "vpw", "DIN_WIDTH")
    prog.edge("vpw", "vp", "din・ctrl")
    prog.edge("sortram", "sort", "", "ctrl", out="SOUTH", into="NORTH")
    prog.edge("clrram", "csel", "", "ctrl", out="SOUTH", into="NORTH")
    prog.edge("vpram", "vpw", "", "ctrl", out="SOUTH", into="NORTH")
    prog.edge("fsm", "sortram", "列號 ram_rd_addr", "ctrl")
    prog.edge("sortram", "clrram", "同一列號，延遲 PACK_PIPE_COUNT 拍", "ctrl")
    prog.edge("clrram", "vpram", "同一列號", "ctrl")

    ram = Panel("3. 設定 RAM 的位址與寫入", spacing=PACK)
    ram.node("addr", "", table=[
        ["*pack_ram_addr（0x04）", "意義"],
        ["[15:4]", "RAM 編號：依序排成 [CLEAR][SORT][VP]，每個 32 bit × 16 列"],
        ["[3:0]", "列號（寫入時列計數也被設成這個值）"],
        ["*pack_ram_data（0x08）", "寫一次 = 一個 RAM 的一列 32 bit"],
        ["!!串流進行中寫 RAM 會打亂排程（DP-7）", ""],
        ["先寫 pack_ctrl，再寫 RAM（每次寫 RAM 都會重新載入 ld_shift）", ""],
    ], kind="table")
    ram.node("cfg", "", table=[
        ["*板級", "CLEAR / SORT / VP RAM 數", "寫入次數"],
        ["CPNX100 SIF 0/1（64 bit, VP 2）", "2 / 18 / 1", "336"],
        ["NV MIPI 參考（64 bit, VP 1）", "2 / 18 / 1", "336"],
        ["Terasic S10（512 bit, VP 4）", "1 / 6 / 1", "128"],
    ], kind="table")

    fsm = Panel("4. 排程 FSM", strict=True)
    fsm.node("IDLE", "IDLE", ["每拍都收 beat", "bypass beat 直接送出"], kind="state", align="left")
    fsm.node("WAIT", "WAIT", ["latency ≠ 0", "累積 latency 拍歷史"], kind="state", align="left")
    fsm.node("RUN", "RUN", ["每列依 ld_shift[0] 讀或不讀", "列號到 max_addr 繞回 0"], kind="state", align="left")
    fsm.node("WAIT2", "WAIT2", ["line 結束且 latency ≠ 0", "不讀輸入，排出歷史"], kind="state", align="left")
    fsm.node("PATTERN", "PATTERN", ["line 結束時列沒跑完", "補 0 跑完剩下的列"], kind="state", align="left")
    fsm.node("PAD", "PAD", ["pad_enable = 1", "輸出 0 補到 64 byte 倍數", "~不補齊時各狀態直接回 IDLE"], kind="state", align="left")
    fsm.edge("IDLE", "WAIT", "非 bypass beat\nlatency ≠ 0", "loop")
    fsm.edge("IDLE", "RUN", "latency = 0", "loop")
    fsm.edge("WAIT", "RUN", "latency 拍到", "loop")
    fsm.edge("RUN", "WAIT2", "tlast / tuser[1]", "loop")
    fsm.edge("RUN", "PATTERN", "列沒跑完", "loop")
    fsm.edge("WAIT2", "PATTERN", "", "loop")
    fsm.edge("PATTERN", "PAD", "列跑完", "loop")
    fsm.edge("PAD", "IDLE", "補齊", "loop")

    ex = Panel("5. 例：host 軟體 Csi10ToPacked10（RAW10），pack_ctrl = 0x11F1FFF7", strict=True)
    ex.node("ex", "", table=[
        ["*欄位", "值", "效果"],
        ["enable [28]", "1", "programmable 生效"],
        ["latency [27:24]", "1", "先累積 1 拍歷史"],
        ["max_addr [23:20]", "F", "16 列一循環"],
        ["pad_enable [16]", "1", "每條 line 補到 64 byte 倍數"],
        ["ld_arr [15:0]", "0xFFF7", "第 3 列不讀輸入：每 15 個輸入 beat（120 B）→ 16 個輸出 beat（128 B）"],
    ], kind="table")
    return [modes, prog, ram, fsm, ex]


# --- dp_pkt_top header FSM -------------------------------------------------------------------
# dp_pkt_top.sv L586-L645 (commit registers), L776-L917 (FSM), L919-L963 (commit, preempt);
# docs/modules/dp_pkt_top.md §4-§5.
def dp_pkt_fsm():
    st = Panel("1. 狀態與轉移（一個 FSM 服務所有 VP 與 host 埠）", strict=True)
    st.node("IDLE", "ROCE_IDLE", ["rrarb 只在這裡給 grant", "有 sif_req：鎖定 VP 與 host", "→ 開始讀狀態 RAM", "~每拍 sif_eof |= sif_wtlast"], kind="state", col=0)
    st.node("LOAD", "ROCE_LOAD_STS", ["等設定 RAM 第一筆", "pkt_is_imm = sif_eof[vp]", "（frame 已結束 → 送 metadata）", "pkt_len = dp_pkt_len << PAGES_TO_CYCLES", "上一包 CRC 就緒 → 寫 CRC RAM"], kind="state", col=1)
    st.node("GRANT", "ROCE_GRANT", ["hdr_type = {pkt_is_imm, pkt_is_1722b}", "決定 fsm_cnt_max（讀幾個 word）", "與 fsm_cnt_target（第幾個 commit）", "dma_len：metadata 128，否則封包長度"], kind="state", col=2)
    st.node("CALC", "ROCE_CALC", ["每拍讀一個設定 word（fsm_cnt++）", "算位址、長度、header 欄位", "fsm_cnt 15：PSN 寫回設定 RAM", "fsm_cnt 17：寫 Eth RAM", "fsm_cnt == target：commit（第 2 圖）", "~停留：fsm_cnt_hold（host 忙／等 commit）"], kind="state", col=3)
    st.node("STORE", "ROCE_STORE", ["回寫狀態 RAM：PSN、下一個位址、", "buf_ptr、frame 編號、旗標", "frame 最後一包 → sif_eof[vp] = 1", "metadata → sif_eof[vp] = 0", "~停留：fsm_cnt < 9"], kind="state", col=4)
    st.node("WAIT", "ROCE_HDR_WAIT", ["等 dp_pkt_hdr（全系統一份）", "送完上一個 header", "~每拍 sif_eof |= sif_wtlast"], kind="state", col=5)
    st.node("pre", "fsm_preempt（LOAD_STS／GRANT／CALC，不是 metadata 時）",
            ["這個 host 有 VP 的 frame 結束待送，但目前選的 VP 沒有；",
             "或 host 被保留（hif_preempt）且目前 VP 已無資料",
             "→ 放棄這次計算回 IDLE：metadata 優先於資料封包",
             "!!條件只看狀態，CALC 已 commit 後也成立：單封包 frame＋md_disable",
             "!!（target 2、max 18）時可能跳過 STORE 的回寫（讀 RTL 推得，未模擬）"],
            kind="warn", col=2, align="left")
    st.edge("IDLE", "LOAD", "|sif_req", "loop")
    st.edge("LOAD", "GRANT", "cfg_ram_rd_valid", "loop")
    st.edge("GRANT", "CALC", "cfg_ram_rd_valid", "loop")
    st.edge("CALC", "STORE", "fsm_cnt == max\n且已 commit", "loop")
    st.edge("STORE", "WAIT", "fsm_cnt ≥ 9", "loop")
    st.edge("WAIT", "IDLE", "hdr_is_busy = 0", "loop", out="NORTH", into="NORTH")
    for s in ("LOAD", "GRANT", "CALC"):
        st.edge(s, "pre", "", "warn", out="SOUTH", into="NORTH")
    st.edge("pre", "IDLE", "回 IDLE", "warn", out="WEST", into="SOUTH")

    cm = Panel("2. CALC 裡的 commit 握手：header 計算與上一包的傳送重疊", strict=True)
    cm.node("at", "at_commit_point", ["fsm_cnt == fsm_cnt_target"], kind="inst")
    cm.node("stall", "pkt_len_en_stall", ["這個 host 上一包還在送", "（hif_busy）→ fsm_cnt 停住"], kind="note")
    cm.node("arm", "commit_arm_comb", ["host 不忙，且 metadata 或 VP 有資料", "→ commit_pending_r = 1"], kind="inst")
    cm.node("commit", "pkt_commit（下一拍）", ["pending、host 不忙、", "沒被 preempt、資料仍有效"], kind="inst")
    cm.node("o1", "pkt_len_en[h] → dp_pkt", ["開始搬 pkt_len 拍 payload（metadata 不送）"], kind="good", align="left")
    cm.node("o2", "hdr_trigger → dp_pkt_hdr", ["開始送 header（第 3 張細節圖）"], kind="good", align="left")
    cm.node("o3", "hif_busy[h] = 1", ["直到這個 host 送出 tlast"], kind="good", align="left")
    cm.edge("at", "stall", "host 忙", "loop")
    cm.edge("at", "arm", "host 不忙", "loop")
    cm.edge("stall", "arm", "上一包 tlast", "loop")
    cm.edge("arm", "commit", "", "loop")
    for o in ("o1", "o2", "o3"):
        cm.edge("commit", o, "", "loop")

    cnt = Panel("3. fsm_cnt → 讀哪個設定 word（RAM 讀取延遲 1 拍）與 target / max", spacing=PACK)
    cnt.node("t1", "", table=[
        ["*fsm_cnt", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "A", "B"],
        ["word", "6", "4", "2", "3", "0", "1", "5", "A", "B", "8", "9", "D"],
        ["內容", "長度", "增量", "起點", "高位", "QP", "rkey", "指標", "IP", "UDP", "MAC lo", "MAC hi", "VLAN"],
    ], kind="table")
    cnt.node("t2", "", table=[
        ["*情況", "fsm_cnt_target", "fsm_cnt_max"],
        ["這個 VP 第一次", "18", "18"],
        ["新 frame／最後一包／metadata", "18", "18"],
        ["中間封包", "7（DUMP_CLK_CYCLES）", "7"],
        ["單封包 frame＋md_disable＋同一 VP", "2", "18"],
        ["中間封包只讀前 7 個 word；IP／UDP／MAC／VLAN／IPv4 checksum 用 Eth RAM 的快取", ""],
    ], kind="table")
    return [st, cm, cnt]


# --- dp_pkt_top header assembly ---------------------------------------------------------------
# dp_pkt_top.sv L1088-L1340 (RoCE / CoE header, WR Immediate, metadata), L1340-L1353 (byte order),
# L1402-L1430 (hdr_formation), L1432-L1507 (gen_hdr_mux), L1522-L1570 (roce_icrc);
# dp_pkt_hdr.sv L57-L190; eth_pkt.sv L246-L280; docs/modules/dp_pkt_top.md §7-§11.
def dp_pkt_header():
    flow = Panel("1. 路徑：欄位 → header 向量 → 逐拍送出 → 和 payload 拼接 → ICRC → eth_pkt（VLAN）", strict=True)
    flow.node("src", "header FSM 讀到、算出、鎖住的值",
              ["設定 RAM：QP、rkey、位址、長度、MAC / IP / 埠、VLAN", "狀態 RAM：PSN、buf_ptr、frame_num",
               "Eth RAM：dest MAC / IP / UDP、IPv4 checksum", "CRC RAM：frame_crc；dp_pkt_ts：sof_ptp",
               "PTP：cur_ptp（hdr_trigger 那拍）"], kind="note", align="left", col=0)
    flow.node("roce", "hdr_roce", ["70 B"], kind="inst", col=1)
    flow.node("imm", "wr_imm", ["ImmDt 4 B"], kind="inst", col=1)
    flow.node("meta", "wr_imm_data", ["metadata 48 B → 128 B"], kind="inst", col=1)
    flow.node("coe", "hdr_coe", ["46 B（1722B）"], kind="inst", col=1)
    flow.node("be", "位元組反轉 → *_be", ["向量的 byte 0", "放到最低位，先送"], kind="logic", col=2)
    flow.node("hdr", "hdr_formation", ["dp_pkt_hdr（全系統一份）", "依 header 類型逐拍送", "IDLE → SEND → LAST"], kind="hier", col=3)
    flow.node("dp", "dp_data_inst × N_HOST", ["dp_pkt：pkt_len 拍 payload", "VP 提早 tlast → 補 0"], kind="hier", col=3)
    flow.node("mux", "gen_hdr_mux × N_HOST", ["header 最後一拍的空位", "用 payload 開頭補上"], kind="logic", col=4)
    flow.node("icrc", "u_roce_icrc × N_HOST", ["RoCE：附加 4 B ICRC", "CoE：直通"], kind="hier", col=5)
    flow.node("eth", "eth_pkt", ["byte 12 插入 VLAN", "（見 eth_pkt 的細節圖）"], kind="hier", col=6)
    for v in ("roce", "imm", "meta", "coe"):
        flow.edge("src", v, "", "ctrl")
        flow.edge(v, "be", "")
    flow.edge("be", "hdr", "*_be 向量")
    flow.edge("hdr", "mux", "hdr_axis（送到這次的 host）")
    flow.edge("dp", "mux", "dp_axis")
    flow.edge("mux", "icrc", "axis")
    flow.edge("icrc", "eth", "axis")

    fields = Panel("2. 欄位與來源（byte 位置是封包內的位置）", spacing=PACK)
    fields.node("roce", "hdr_roce（70 B）", table=[
        ["*層", "byte", "內容與來源"],
        ["Eth", "0–13", "dest MAC ← Eth RAM；src MAC 本機；type 0x0800"],
        ["IPv4", "14–33", "total length = dma_len + 60（WR Imm + 64）；checksum ← Eth RAM"],
        ["UDP", "34–41", "src 埠 dp_pkt_dev_udp_port；dst 埠 ← Eth RAM；length = dma_len + 40 / 44"],
        ["BTH", "42–53", "opcode 0x2A WRITE／0x2B WRITE w/ Imm；dest QP ← DP_QP；PSN"],
        ["RETH", "54–69", "VA ← roce_vaddr（metadata：roce_imm_vaddr）；R_Key ← DP_RKEY；DMA length = dma_len"],
    ], kind="table")
    fields.node("coe", "hdr_coe（46 B，IEEE 1722B）", table=[
        ["*層", "byte", "內容與來源"],
        ["Eth", "0–13", "dest MAC ← DP_HOST_MAC；type 0x22F0"],
        ["AVTP", "14–25", "subtype 0x82、sv、stream_id 常數"],
        ["GISF", "26–37", "ACF msg 0x0C；image_sensor_id = VP；timestamp = cur_ptp（送出時間）"],
        ["CoE", "38–45", "sequence = psn[7:0]；channel = DP_QP[5:0]；flags；byte_offset = roce_addr[27:0]"],
        ["flags[3:0]：1 = frame 開始、2 = metadata；flags[7:4]：1 = line 結束", "", ""],
    ], kind="table")
    fields.node("meta", "metadata（48 B，補 0 到 128 B）", table=[
        ["*byte", "內容"],
        ["0–3", "flags {bpw_only, unsync}"],
        ["4–11", "PSN、frame_crc"],
        ["12–23", "sof_ptp（frame 開始時間）"],
        ["24–35", "bytes_written、frame_num"],
        ["36–47", "cur_ptp（metadata 送出時間）"],
    ], kind="table")
    fields.node("imm", "ImmDt（4 B）", table=[
        ["*內容", "用途"],
        ["{psn[19:0], buf_ptr[11:0]}", "host 的 completion 由此知道是哪個 buffer"],
    ], kind="table")

    asm = Panel("3. header 類型與拼接（例：HOST_WIDTH 64 bit）", strict=True)
    asm.node("types", "i_header_type = {is_data_wr_imm, pkt_is_imm, pkt_is_1722b}", table=[
        ["*類型", "內容", "長度"],
        ["000", "RoCE header（之後接資料）", "70 B"],
        ["?01", "CoE header（之後接資料）", "46 B"],
        ["010", "RoCE + ImmDt + metadata 128 B（只有 header）", "202 B"],
        ["?11", "CoE + metadata 128 B（只有 header）", "174 B"],
        ["100", "RoCE + ImmDt（md_disable 的最後一包，之後接資料）", "74 B"],
    ], kind="table")
    asm.node("beats", "gen_hdr_mux 的輸出（RoCE，70 B header）", table=[
        ["*拍", "byte 0–7 的內容"],
        ["0 – 7", "header byte 0–63"],
        ["8", "header byte 64–69（6 B）＋ payload byte 0–1（2 B）"],
        ["9 …", "{本拍 payload 低 2 B, 上一拍 payload 高 6 B}：payload 整體錯位 2 B"],
        ["最後", "tkeep 只標有效 byte（依 header 類型預先算好的餘數）"],
        ["metadata 只送 header：這時 dp_axis_tready = 0，payload 不動", ""],
    ], kind="table")
    asm.edge("types", "beats", "hdr_axis + dp_axis")
    return [flow, fields, asm]


# --- eth_pkt VLAN insertion ----------------------------------------------------------------------
# eth_pkt.sv L246-L280; axis_insert.sv L44-L71 (parameters), L92-L106 (per-packet enable),
# L150-L322 (states, data paths, tkeep); docs/modules/eth_pkt.md §4, docs/modules/lib.md §axis_insert.
def eth_pkt_vlan():
    vlan = Panel("1. 每個封包自己決定要不要 VLAN：axis_insert（INSERT_OFFSET 96 bit、INSERT_WIDTH 32 bit）", strict=True)
    vlan.node("tu", "tuser（17 bit）", ["{插入, TCI[15:0]}", "dp 封包：VP 設定 RAM 的 DP_VLAN", "Event 封包：ctrl_evt_vlan"], kind="port")
    vlan.node("arb", "u_data_cmd_arb → u_arb_axis_reg", ["6 個來源封包級優先權仲裁"], kind="inst")
    vlan.node("tag", "vlan_tag_be", ["{0x81, 0x00, TCI[15:8], TCI[7:0]}"], kind="logic")
    vlan.node("ins", "u_vlan_add（axis_insert）", ["封包第一拍鎖住 i_enable（tuser[16]）", "之後的 byte 全部往後移 4 B"], kind="hier")
    vlan.node("reg", "u_ins_axis_reg → MAC", kind="port")
    vlan.edge("tu", "arb", "")
    vlan.edge("arb", "ins", "reg_axis")
    vlan.edge("arb", "tag", "reg_axis_tuser", "ctrl")
    vlan.edge("tag", "ins", "i_insert_data", "ctrl")
    vlan.edge("ins", "reg", "ins_axis")

    w64 = Panel("2. VLAN 插入逐拍：64 bit（S_DATA → S_DATA_INSERT → S_REG_DATA → S_REG_PAD）", strict=True)
    w64.node("w64", "", table=[
        ["*輸出拍", "狀態", "byte 0–7 的內容（括號是原封包的 byte）"],
        ["0", "S_DATA", "(0–7)：dest MAC、src MAC 前 2 B"],
        ["1", "S_DATA_INSERT", "(8–11) src MAC 後 4 B ＋ VLAN 81 00 TCI"],
        ["2 …", "S_REG_DATA", "{本拍輸入低 4 B, 上一拍輸入高 4 B}：(12–15)(16–19)… 整體錯 4 B"],
        ["最後", "S_REG_PAD", "原最後一拍超過 4 B 有效 → 多送一拍，這拍對輸入拉低 tready"],
    ], kind="table")
    w512 = Panel("3. VLAN 插入逐拍：512 bit（插入點在第一拍內，S_DATA → S_REG_DATA → S_REG_PAD）", strict=True)
    w512.node("w512", "", table=[
        ["*輸出拍", "狀態", "byte 0–63 的內容（括號是原封包的 byte）"],
        ["0", "S_DATA", "(0–11) ＋ VLAN 4 B ＋ (12–59)"],
        ["1 …", "S_REG_DATA", "{本拍輸入低 60 B, 上一拍輸入高 4 B}"],
        ["最後", "S_REG_PAD", "原最後一拍超過 60 B 有效時多送一拍"],
    ], kind="table")
    return [vlan, w64, w512]


# --- axis_reg -------------------------------------------------------------------------------------
# axis_reg.sv L48-L76 (control), L81-L95 (data), L98-L102 (load, outputs); docs/modules/lib.md.
def axis_reg_skid():
    path = Panel("1. SKID = 1：兩格暫存，tready 也是暫存器輸出（切斷下游 ready 到上游的組合路徑）", strict=True)
    path.node("in", "上游", ["i_axis_rx_tvalid / tdata"], kind="port", col=0)
    path.node("sr", "skid 暫存 sr", ["輸出卡住時，接住", "這拍上游已送出的 beat"], kind="inst", col=1)
    path.node("mux", "r 的來源", ["skid = 1 → sr", "skid = 0 → 上游"], kind="logic", col=2)
    path.node("r", "輸出暫存 r", ["o_axis_tx_tvalid / tdata"], kind="inst", col=3)
    path.node("out", "下游", ["i_axis_tx_tready"], kind="port", col=4)
    path.node("load", "load = !r_valid || 下游 ready", ["r 是空的，或 r 這拍正在送出"], kind="logic", col=3)
    path.node("rdy", "o_axis_rx_tready = r_axis_ready", ["= !skid（暫存器）"], kind="note", col=1)
    path.edge("in", "sr", "!load 時寫入")
    path.edge("in", "mux", "")
    path.edge("sr", "mux", "")
    path.edge("mux", "r", "load 時寫入")
    path.edge("r", "out", "")
    path.edge("load", "mux", "", "ctrl", out="NORTH", into="SOUTH")
    path.edge("load", "rdy", "skid 狀態", "ctrl", out="WEST", into="EAST")

    fsm = Panel("2. 兩個狀態", strict=True)
    fsm.node("N", "skid = 0（tready = 1）", ["load：r ← 上游", "!load 且上游 valid：sr ← 上游"], kind="state", align="left", col=0)
    fsm.node("S", "skid = 1（tready = 0）", ["load：r ← sr", "!load：保持"], kind="state", align="left", col=1)
    fsm.edge("N", "S", "!load 且上游 valid\n（r 卡住時又收到一個）", "loop")
    fsm.edge("S", "N", "load（r 送出）", "loop", out="NORTH", into="NORTH")

    ex = Panel("3. 逐拍：下游停一拍半（SKID = 1）", strict=True)
    ex.node("t", "", table=[
        ["*拍", "下游 ready", "上游送出", "tready", "r（輸出）", "sr", "說明"],
        ["0", "1", "A", "1", "—", "—", "load：r ← A"],
        ["1", "0", "B", "1", "A", "—", "r 卡住：B 進 sr，tready 下一拍變 0"],
        ["2", "0", "（C 等待）", "0", "A", "B", "保持"],
        ["3", "1", "（C 等待）", "0", "A 送出", "B", "load：r ← sr，tready 下一拍回 1"],
        ["4", "1", "C", "1", "B 送出", "—", "load：r ← C"],
        ["5", "1", "—", "1", "C 送出", "—", "輸出沒有空拍"],
    ], kind="table")
    cmp = Panel("4. 兩種設定", spacing=PACK)
    cmp.node("c", "", table=[
        ["*", "SKID = 0", "SKID = 1（預設）"],
        ["容量", "1 格", "2 格（r + sr）"],
        ["tready", "= load（組合：下游 ready 直接傳到上游）", "暫存器：= !skid"],
        ["吞吐量", "滿速", "滿速（停頓後也沒有空拍）"],
        ["用途", "只切斷資料路徑", "同時切斷 ready 路徑（時序）"],
        ["只有 tvalid / tdata / tready：呼叫端把 {tdata, tlast, tkeep, tuser} 串成 DWIDTH 一起送", "", ""],
    ], kind="table")
    return [path, fsm, ex, cmp]


# --- rrarb / priority_arb ---------------------------------------------------------------------------
# rrarb.sv L130-L140 (ptr update), L136-L146 (lock / gnt), L148-L211 (grouped search), L213-L221;
# priority_arb.sv L50-L66; dp_pkt_top.sv L684-L739 (served mask, idle); axis_arb.sv L96-L153.
def arb_lock():
    dec = Panel("1. 每拍怎麼決定 grant（rrarb 與 priority_arb 相同，只差「挑新的」那一步）", strict=True)
    dec.node("req", "req[WIDTH]", ["誰在請求"], kind="port")
    dec.node("lock", "lock？", ["上一拍的 grant 那一路 req 還在", "（或 STICKY_EN 且不是 idle）"], kind="logic")
    dec.node("keep", "gnt = gnt_d1", ["繼續給同一路"], kind="good")
    dec.node("idle", "idle？", ["由使用端決定何時可以換人"], kind="logic")
    dec.node("zero", "gnt = 0", ["不是 idle：不給新的"], kind="note")
    dec.node("rr", "rrarb：從 ptr 起找第一個 req", ["8 個一組：ptr 所在組 ≥ ptr → 之後的組", "→ 之前的組 → ptr 所在組 < ptr", "idle 時 ptr ← 這次 grant + 1"], kind="state", align="left")
    dec.node("pr", "priority_arb：index 最小的 req", ["0 最優先"], kind="state", align="left")
    dec.edge("req", "lock", "")
    dec.edge("lock", "keep", "是", "loop")
    dec.edge("lock", "idle", "否", "loop")
    dec.edge("idle", "zero", "否", "loop")
    dec.edge("idle", "rr", "是（ROUND_ROBIN）", "loop")
    dec.edge("idle", "pr", "是（PRIORITY）", "loop")

    use = Panel("2. 使用端怎麼給 idle 與 req", spacing=PACK)
    use.node("u", "", table=[
        ["*使用端", "req", "idle", "結果"],
        ["axis_arb", "每一路輸入的 tvalid", "!pkt_active（不在封包中間）", "封包級仲裁：封包中間不換人"],
        ["dp_pkt_top", "sif_req：VP 有資料且這一輪還沒服務過", "header FSM 在 IDLE", "每個 host 每輪每個 VP 一次，frame 結束的 VP 優先"],
    ], kind="table")
    use.node("w", "注意：持有者的 req 不掉就不換人", [
        "lock 只看上一拍的 grant 與 req，所以即使 idle，持有者的 req 一直在就一直拿到 grant；",
        "輪替只發生在持有者 req 掉下來的那一拍。RTL 的 assertion asrt_req_fall_liveness 也假設 req 終究會掉。",
        "dp_pkt_top 用「這一輪已服務」遮罩讓 req 掉下來；axis_arb 的 req 是 tvalid，",
        "!!某一路封包之間 tvalid 不斷時會一直持有，其他輸入要等它空一拍（讀 RTL 推得，未模擬）"], kind="warn", align="left")
    return [dec, use]


# --- axis_arb -------------------------------------------------------------------------------------
# axis_arb.sv L62-L93 (input regs), L97-L112 (pkt_active), L114-L151 (arbiter), L153 (tready),
# L155-L166 (output reg); eth_pkt.sv L111-L117.
def axis_arb_pkt():
    p = Panel("1. 封包級仲裁：grant 只在封包之間改變", strict=True)
    p.node("in", "i_axis_*[N_INPT]", kind="port")
    p.node("ir", "u_in_axis_reg × N_INPT", ["REG[i] = 1 時才有；SKID[i] 可選", "{tdata, tlast, tkeep, tuser} 一起暫存"], kind="inst")
    p.node("mux", "依 gnt_idx 選一路", ["tready 只給被選中的那一路，", "且輸出暫存有空間時"], kind="logic")
    p.node("or", "u_in_axis_reg（輸出，SKID）", ["多帶 gnt_idx → o_axis_idx"], kind="inst")
    p.node("out", "o_axis_*", ["o_axis_idx：這包來自哪一路"], kind="port")
    p.node("act", "pkt_active", ["被選中那一路 valid 且非 tlast → 1", "valid 且 tlast → 0"], kind="logic")
    p.node("arb", "rrarb 或 priority_arb", ["ARB_TYPE 決定", "idle = !pkt_active"], kind="hier")
    p.edge("in", "ir", "axis × N")
    p.edge("ir", "mux", "r_axis_* × N")
    p.edge("mux", "or", "axis")
    p.edge("or", "out", "axis")
    p.edge("ir", "arb", "req = r_axis_tvalid", "ctrl")
    p.edge("act", "arb", "idle", "ctrl")
    p.edge("arb", "mux", "gnt、gnt_idx", "ctrl")
    t = Panel("2. HSB 裡的設定", spacing=PACK)
    t.node("t", "", table=[
        ["*實例", "ARB_TYPE", "說明"],
        ["eth_pkt：u_data_cmd_arb", "PRIORITY", "SKID = 5'b01011：資料、PTP、pause、bridge 等高速路徑有 skid"],
        ["rx_ls_parser：輸入與輸出仲裁", "ROUND_ROBIN", "所有 host 埠共用一份 ECB / ARP / BOOTP 引擎"],
        ["grant 規則（何時換人、持有者 req 不掉時）見 rrarb 的細節圖", "", ""],
    ], kind="table")
    return [p, t]


# --- axis_buffer ----------------------------------------------------------------------------------
# axis_buffer.sv L64-L76 (widths), L90-L110 (input gearbox), L140-L197 (FIFO), L198-L218 (write side),
# L254-L321 (WAIT2SEND counters), L323-L328 (read enable), L470-L520 (skid, output gearbox).
def axis_buffer_path():
    w = Panel("1. 寫入端（in_clk）：寬度只會放寬到 CENTER_WIDTH（兩端中較寬者）", strict=True)
    w.node("in", "i_axis_rx_*", ["IN_DWIDTH"], kind="port")
    w.node("ig", "u_axis_in_gearbox", ["IN → CENTER"], kind="inst")
    w.node("wr", "寫入", ["{tlast, tkeep → 最高有效 byte index,", " tdata, tuser} 寫進 FIFO", "tready = 暫存的 !afull || NO_BACKPRESSURE"], kind="logic")
    w.node("fifo", "FIFO", ["DUAL_CLOCK = 0：sc_fifo", "DUAL_CLOCK = 1：dc_fifo_stub（Gray 指標）"], kind="hier")
    w.node("cnt", "in_pkt_cnt（WAIT2SEND）", ["寫入一個 tlast → + 1", "雙時脈：Gray code 送到讀出端"], kind="logic")
    w.edge("in", "ig", "axis")
    w.edge("ig", "wr", "gbx_axis")
    w.edge("wr", "fifo", "fifo_din")
    w.edge("wr", "cnt", "tlast 寫入", "ctrl")
    r = Panel("2. 讀出端（out_clk）：WAIT2SEND 時有完整封包才讀，最後縮窄到 OUT_DWIDTH", strict=True)
    r.node("fifo", "FIFO", ["fifo_dout"], kind="hier")
    r.node("sync", "packet_available", ["in_pkt_cnt 經 2 級同步", "≠ out_pkt_cnt → 有完整封包"], kind="logic")
    r.node("rd", "讀出控制", ["fifo_rden = 非空 && clear_to_send", "&& 不在 latency 等待 && 可預讀", "送出 tlast 那拍不讀 → 封包間至少空一拍"], kind="logic")
    r.node("reg", "u_axis_reg（OUTPUT_SKID）", ["skid 暫存"], kind="inst")
    r.node("og", "u_axis_out_gearbox", ["CENTER → OUT"], kind="inst")
    r.node("out", "o_axis_tx_*", ["OUT_DWIDTH", "!tvalid 時輸出清 0"], kind="port")
    r.edge("fifo", "rd", "fifo_dout")
    r.edge("sync", "rd", "clear_to_send", "ctrl")
    r.edge("rd", "reg", "cdc_axis")
    r.edge("reg", "og", "reg_axis")
    r.edge("og", "out", "axis")
    t = Panel("3. 參數與注意事項", spacing=PACK)
    t.node("t", "", table=[
        ["*參數", "作用"],
        ["IN_DWIDTH / OUT_DWIDTH", "兩端寬度；比例必須是整數（axis_gearbox）"],
        ["BUF_DEPTH", "FIFO entry 數（以 CENTER_WIDTH 計）"],
        ["WAIT2SEND", "1 = 整包寫完才開始讀（下游看到的封包不會中途斷流）"],
        ["DUAL_CLOCK", "1 = 跨時脈（dc_fifo_stub，預留給廠商換成原生 FIFO）"],
        ["NO_BACKPRESSURE", "1 = 輸入永遠 tready，滿了就丟 beat"],
        ["ALMOST_FULL_DEPTH / ALMOST_EMPTY_DEPTH", "o_fifo_afull / o_fifo_aempty 門檻"],
        ["OUTPUT_SKID", "輸出暫存是否為 skid（見 axis_reg）"],
        ["!!NO_BACKPRESSURE = 1 且 WAIT2SEND = 1：滿時丟掉的 tlast 仍被計數，之後整包放行失效（見 rx_parser 注意事項 5）", ""],
    ], kind="table")
    return [w, r, t]


# --- virtual_port -------------------------------------------------------------------------------
# virtual_port.sv L24-L30 (sizes), L153-L170 (static VP), L176-L193 (tlast count), L195-L226 (FIFO),
# L228-L256 (output gating); docs/modules/packetizer.md §6.
def virtual_port_flow():
    p = Panel("1. 從 packetizer 輸出挑出自己的那一段，跨到 HIF 時脈，夠一包才讓 dp_pkt_top 看見", strict=True)
    p.node("din", "din（DIN_WIDTH）", ["＋ ctrl = {select, commit}", "（VP RAM 或 bypass 給的）"], kind="port", col=0)
    p.node("sel", "選段", ["commit && din_valid → wr_en", "vp_wr_data = din[select × VP_SIZE +: VP_SIZE]"], kind="logic", col=1)
    p.node("buf", "axis_buffer", ["VP_SIZE → DOUT_WIDTH", "雙時脈：SIF → HIF", "NO_BACKPRESSURE = 1", "深度 ≈ 2 包、afull 7/8"], kind="hier", col=2)
    p.node("gate", "輸出閘控", ["tvalid 只在下列任一成立時放行：", "FIFO 至少約一包（!almost_empty）", "下游正在取（i_axis_tready）", "FIFO 裡已有 frame 結尾"], kind="logic", col=3, align="left")
    p.node("out", "o_axis_* → dp_pkt_top", ["tkeep 固定全 1、tuser 固定 0"], kind="port", col=4)
    p.node("tl", "tlast_buffered", ["寫入 tlast → pulse_sync 到 HIF → + 1", "送出 tlast → − 1（2 bit）"], kind="logic", col=2)
    p.node("af", "almost_full → packetizer", ["pack_tready = 0：停止讀 SIF"], kind="note", col=2)
    p.edge("din", "sel", "")
    p.edge("sel", "buf", "wr_en・vp_wr_data")
    p.edge("buf", "gate", "w_axis_tvalid・tdata")
    p.edge("gate", "out", "axis")
    p.edge("sel", "tl", "tlast 寫入", "ctrl")
    p.edge("tl", "gate", "有 frame 結尾", "ctrl")
    p.edge("buf", "af", "o_fifo_afull", "ctrl", out="SOUTH", into="NORTH")
    t = Panel("2. FIFO 大小（MTU 扣 79 byte header 預留）", spacing=PACK)
    t.node("t", "", table=[
        ["*", "MTU 4096・64 bit", "MTU 1500・64 bit", "MTU 4096・512 bit"],
        ["AE_FLAG ≈ 一包", "503", "178", "63"],
        ["深度 2 × AE_FLAG（實體補到 2 的次方）", "1006（1024）", "356（512）", "126（128）"],
        ["AF_FLAG（7/8）", "875", "308", "105"],
        ["效果：dp_pkt_top 一旦開始取一包就不會斷流，除非 frame 已經結束", "", "", ""],
    ], kind="table")
    return [p, t]


# --- axis_remove (VLAN removal in rx_parser) ---------------------------------------------------
# axis_remove.sv L44-L73 (parameters), L104-L120 (per-packet enable), L168-L230 (data mux),
# L300-L349 (states), L354-L355 (extra cycle); rx_parser.sv L745-L756.
def axis_remove_vlan():
    p = Panel("1. rx_parser 去掉 VLAN：REMOVE_OFFSET 96 bit、REMOVE_WIDTH 32 bit（byte 12–15）", strict=True)
    p.node("in", "buf_axis_*", ["u_axis_inp_buffer 讀出"], kind="port")
    p.node("en", "i_enable = buf_is_vlan && !buf_is_btx", ["封包第一拍鎖進 pkt_enable"], kind="logic")
    p.node("rm", "u_vlan_remove（axis_remove）", ["存 R_CYCLES 拍，拼接時跳過 byte 12–15", "未啟用：資料直接通過"], kind="hier")
    p.node("out", "buf_rmv_axis_* → 分流", kind="port")
    p.edge("in", "rm", "axis")
    p.edge("en", "rm", "i_enable", "ctrl")
    p.edge("rm", "out", "axis")
    w64 = Panel("2. 64 bit 逐拍（S_REG_FILL → S_REG → S_REG_FIRST → S_REG_STEADY → S_REG_LAST）", strict=True)
    w64.node("t", "", table=[
        ["*輸出拍", "狀態", "byte 0–7 的內容（括號是原封包的 byte）"],
        ["—", "S_REG_FILL", "先存第一拍，不輸出"],
        ["0", "S_REG", "(0–7)"],
        ["1", "S_REG_FIRST", "(8–11) ＋ (16–19)：跳過 VLAN 的 (12–15)"],
        ["2 …", "S_REG_STEADY", "{本拍輸入低 4 B, 上一拍輸入高 4 B}：(20–27)(28–35)… 整體提前 4 B"],
        ["最後", "S_REG_LAST", "原最後一拍超過 4 B 有效 → 多送一拍 {0, 上一拍高 4 B}"],
    ], kind="table")
    w512 = Panel("3. 512 bit 逐拍（移除點在第一拍內）", strict=True)
    w512.node("t", "", table=[
        ["*輸出拍", "狀態", "byte 0–63 的內容"],
        ["0", "S_REG", "(0–11) ＋ (16–63) ＋ 下一拍的 (64–67)"],
        ["1 …", "S_REG_STEADY", "{本拍輸入低 4 B, 上一拍輸入高 60 B}"],
        ["最後", "S_REG_LAST", "原最後一拍超過 4 B 有效時多送一拍"],
    ], kind="table")
    return [p, w64, w512]


DETAILS = {
    "packetizer_prog": packetizer_prog,
    "dp_pkt_fsm": dp_pkt_fsm,
    "dp_pkt_header": dp_pkt_header,
    "eth_pkt_vlan": eth_pkt_vlan,
    "axis_reg_skid": axis_reg_skid,
    "arb_lock": arb_lock,
    "axis_arb_pkt": axis_arb_pkt,
    "axis_buffer_path": axis_buffer_path,
    "virtual_port_flow": virtual_port_flow,
    "axis_remove_vlan": axis_remove_vlan,
}
