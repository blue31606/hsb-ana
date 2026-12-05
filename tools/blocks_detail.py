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
        ["!串流進行中寫 RAM 會打亂排程（DP-7）", ""],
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
             "!條件只看狀態，CALC 已 commit 後也成立：單封包 frame＋md_disable",
             "!（target 2、max 18）時可能跳過 STORE 的回寫（讀 RTL 推得，未模擬）"],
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


DETAILS = {
    "packetizer_prog": packetizer_prog,
    "dp_pkt_fsm": dp_pkt_fsm,
    "dp_pkt_header": dp_pkt_header,
    "eth_pkt_vlan": eth_pkt_vlan,
}
