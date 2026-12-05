"""Hand-written notes for tools/gen_blocks.py: what the RTL structure alone does not say.

NOTES[module] may hold:
  intro    a paragraph printed above the diagram
  logic    named blocks of the module's own always / assign logic, drawn as hexagons.
           Each edge end that goes to the module's own logic is routed to the first block
           whose `nets` regex matches the net name; `group` puts the block in its own frame.
  default  name of the block that takes the nets no `logic` entry matches
  links    extra edges between logic blocks or instances: (from, to, label[, arrow])
  modes    titles for generate frames, keyed by the block label or by an instance inside

Every name here was read from the source at the pinned commit; the diagrams stay generated,
these notes only name and group what the generator found.
"""

NOTES = {
    "HOLOLINK_top": {
        "default": "頂層 glue<br/>init_done 閘控・MAC 位址・pause 合併",
    },

    "dp_pkt_top": {
        "intro": (
            "Data Plane 封包器。上半是全系統共用的一份：`axis_sif_arb`（rrarb）選出 VP，header FSM 讀設定 RAM 與"
            "狀態 / CRC / Eth 三個 RAM 算出 header 向量，交給**唯一一個** `hdr_formation`（dp_pkt_hdr）轉成 AXIS；"
            "FSM 在 HDR_WAIT 等它不忙才回 IDLE，所以各 host 埠的 header 是輪流產生的。下半是每個 host 埠一份："
            "`dp_data_inst`（dp_pkt）搬 payload 與算 frame CRC、`gen_hdr_mux` 把 header 與 payload 拼成一個封包、"
            "`u_roce_icrc` 附加 ICRC（CoE 直通）。狀態、CRC、Eth RAM 是本模組內的分散式 RAM 陣列，不是 instance。"
        ),
        "logic": [
            {"id": "fsm", "label": "header FSM（roce_state）<br/>IDLE→LOAD_STS→GRANT→CALC→STORE→HDR_WAIT",
             "nets": r"^(sif_|arb_idle|cfg_ram|w_cfg_ram|pkt_len_en|cur_pkt_len|hdr_trigger|w_hdr_type|wr_imm|"
                     r"hdr_roce_be|hdr_coe_be|ram_rd|sof_ptp|hdr_is_busy|hif_not_busy_soon|crc_|ctrl_reg|stat_reg|hif_tuser|"
                     r"unsync)"},
            {"id": "sts", "label": "狀態 RAM（sts_ram）<br/>psn・buf_ptr・vaddr・frame_num"},
            {"id": "crcram", "label": "CRC RAM（crc_ram）<br/>frame CRC 中間值"},
            {"id": "ethram", "label": "Eth RAM（eth_ram）<br/>MAC・IP・UDP・checksum・VLAN"},
            {"id": "stitch", "label": "header + payload 拼接<br/>dout_axis", "group": "每個 host 埠 × N_HOST（gen_hdr_mux）",
             "nets": r"^(dp_axis_|hdr_axis_|dout_axis_|hif_is_1722b)"},
        ],
        "links": [
            ("fsm", "sts", "讀（LOAD_STS）／回寫（STORE）", "<-->"),
            ("fsm", "crcram", "讀／回寫", "<-->"),
            ("fsm", "ethram", "寫（fsm_cnt 17）／讀", "<-->"),
        ],
        "details": [
            {"title": "header FSM 怎麼轉、每個狀態做什麼", "file": "dp_pkt_fsm",
             "text": "一個 FSM 服務所有 VP 與 host 埠。IDLE 時 rrarb 選出 VP；LOAD_STS 到 CALC 逐拍讀這個 VP 的設定 "
                     "word 並算出位址與 header 欄位；到 `fsm_cnt_target` 時做 commit 握手，同時啟動 `dp_pkt`（payload）"
                     "與 `dp_pkt_hdr`（header）；STORE 回寫狀態 RAM；HDR_WAIT 等共用的 header 產生器空下來。中間封包只讀 "
                     "7 個 word，而且 commit 可以等上一包快送完時才發生，所以 header 計算與上一包的傳送重疊"
                     "（見 [performance §3](../../performance.md#3-hsb-內部的封包間隔逐拍模型)）。紅色是 preempt："
                     "有 frame 結束待送時放棄資料封包的計算，讓 metadata 先送。"},
            {"title": "header 怎麼組裝", "file": "dp_pkt_header",
             "text": "FSM 讀設定、狀態、Eth RAM 與位址計算的結果，組成 RoCE（70 B）、CoE（46 B）、ImmDt 與 metadata "
                     "四種向量，位元組反轉後交給唯一一個 `hdr_formation` 依 header 類型逐拍送出；每個 host 埠的 "
                     "`gen_hdr_mux` 再把 header 與 `dp_pkt` 的 payload 接成一個封包，經 `roce_icrc` 送往 `eth_pkt`。"},
        ],
        "modes": {
            "gen_host_rx_axis": "每個 host 埠 × N_HOST（gen_host_rx_axis）",
            "gen_roce_icrc": "每個 host 埠 × N_HOST（gen_roce_icrc）",
            "u_axis_reg": "N_INPT > 16 時多一級暫存",
        },
    },

    "packetizer_top": {
        "intro": (
            "`PACKETIZER_ENABLE`（每個 SIF 的合成參數）三選一：**2 = static**（`packetizer_static_inst`，合成時決定的"
            "固定 pattern，執行時用 `pack_scratch` 選）、**1 = programmable**（`packetizer_inst`，排序網路加設定 RAM，"
            "可做任意位元重排）、**0 = bypass**（`bypass_vp`，資料不重排直接寫 VP，只有 VP 0 或 `duplicate` 複製）。"
            "三種模式共用本層的輸入接收、SOF 偵測、背壓與排程 FSM；VP（`virtual_port`）在 static / programmable "
            "時包在子模組裡，bypass 時直接在本層。programmable 模式怎麼用 `pack_ctrl` 與 CLEAR / SORT / VP RAM "
            "排程，見 [packetizer](packetizer.md) 的細節圖。"
        ),
        "logic": [
            {"id": "rx", "label": "輸入接收・SOF 偵測・背壓<br/>pkt_active・last_buf・pack_tready",
             "nets": r"^(i_axis_|sif_sof|out_is_last|last_|w_vp_|pack_tready|buf_)"},
            {"id": "fsm", "label": "排程 FSM<br/>IDLE・WAIT・RUN・WAIT2・PATTERN・PAD",
             "nets": r"^(pack_|PACK_IDLE|state$|ram_|static_pattern|wr_en|stat_reg|ctrl_reg)"},
        ],
        "links": [("rx", "fsm", "收到的 beat（buf_rd_val）")],
        "modes": {
            "gen_static_pack_inst": "static：PACKETIZER_ENABLE = 2（固定 pattern 查表）",
            "gen_pack_inst": "programmable：PACKETIZER_ENABLE = 1（排序網路＋設定 RAM）",
            "gen_bypass_vp": "bypass：PACKETIZER_ENABLE = 0（直接寫 VP）",
        },
    },

    "packetizer": {
        "intro": (
            "programmable 模式（`PACKETIZER_ENABLE = 1`）的資料路徑。輸入先存進 `NUM_CYCLES` 拍的歷史，每個歷史拍"
            "各有一個 `sort_inst`（odd_even_gen）做位元置換，交換點由設定 RAM 的 SORT 組控制；cycle select 從各拍的"
            "排序結果取值，再依 VP RAM 的 select / commit 寫進 `vp_inst`。設定 RAM 依序是 CLEAR、SORT、VP 三組。"
        ),
        "logic": [
            {"id": "hist", "label": "輸入歷史 din_pipe<br/>NUM_CYCLES 拍",
             "nets": r"^(din|sort_din|tuser_pipe|din_\w*_pipe)"},
            {"id": "ram", "label": "設定 RAM<br/>CLEAR・SORT・VP",
             "nets": r"^(ram_|sort_sel|clear|cycle_sel)"},
        ],
        "details": [
            {"title": "programmable 模式怎麼排：pack_ctrl 與 CLEAR / SORT / VP RAM", "file": "packetizer_prog",
             "text": "排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定"
                     "這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出"
                     "單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 "
                     "`PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 "
                     "[packetizer_raw10](../../timing/packetizer_raw10.svg)。"},
        ],
        "modes": {
            "sort_inst_gen": "每個歷史拍一個 × NUM_CYCLES",
            "VP": "每個 VP × VP_COUNT",
        },
    },

    "virtual_port": {
        "intro": (
            "一個 Virtual Port：依 `{select, commit}` 把 `din[select × VP_SIZE +: VP_SIZE]` 寫進 `axis_buffer`"
            "（雙時脈 FIFO，SIF → HIF），輸出端在 FIFO 還是 almost empty、又沒有 frame 結尾時先不放行，"
            "讓 `dp_pkt` 取資料時不會斷流。"
        ),
        "logic": [
            {"id": "wr", "label": "寫入選擇<br/>select・commit", "nets": r"^(ctrl|din|vp_wr_data|wr_en|in_is_last$)"},
            {"id": "gate", "label": "輸出閘控<br/>almost empty・tlast_buffered", "nets": r"^(fifo_|in_is_last_sync|o_axis_)"},
        ],
    },

    "rx_parser": {
        "intro": (
            "每個 host 埠一份。資料整包進 `u_axis_inp_buffer`（store-and-forward），同時 `axis_to_hdr` 抽出前 58 byte "
            "做欄位抽取與分類，結果與 IPv4 checksum、FCS 分別排進 `hdr_buffer`、`ipv4_buffer`、`fcs_buffer`；"
            "三者都有資料時讀出控制放行一個封包，經 `u_vlan_remove` 剝 VLAN 後依分類送到 STX / PTP / LS / Bridge。"
        ),
        "logic": [
            {"id": "cls", "label": "欄位抽取・分類・IPv4 checksum<br/>is_stx・is_ls・is_ptp・is_btx",
             "nets": r"^(hdr_din|proc_pipeline|parser_|is_|r_is_vlan|r_vlan_tci|i_dev_|o_ptp_sync_msg|hdr_vec|hdr_valid)"},
            {"id": "rd", "label": "讀出控制・分流<br/>hdr_ready → hdr_rden",
             "nets": r"^(hdr_rden|\w*_empty$|ack_pkt|o_stx_axis_tuser|buf_)"},
        ],
        "default": "暫存器・統計",
        "modes": {"u_roce_ack": "RC 時（ENABLE_ROCE_ACK）", "u_vlan_remove": "VLAN_DISABLE = 0"},
    },

    "eth_pkt": {
        "intro": (
            "每個 host 埠一份，封包進 MAC 前的最後一級：`u_data_cmd_arb` 以封包為單位做 6 埠固定優先權仲裁"
            "（0 DP、1 PTP、2 ACK、3 LS、4 PAUSE、5 Bridge），`u_vlan_add` 依 `tuser` 插入 VLAN。"
        ),
        "default": "DP 間隔・MAC 逾時・統計",
        "modes": {"u_vlan_add": "VLAN_DISABLE = 0（插入 VLAN）"},
        "details": [
            {"title": "VLAN 怎麼插入", "file": "eth_pkt_vlan",
             "text": "每個來源用自己的 `tuser`（17 bit：`{插入, TCI}`）決定要不要帶 VLAN；`u_vlan_add`（`axis_insert`）在封包"
                     "第一拍鎖住這個決定，在 byte 12（兩個 MAC 位址之後）插入 `81 00` 與 TCI，之後的 byte 全部往後移 4 byte。"
                     "插入點落在第幾拍由 `HOST_WIDTH` 決定，所以 64 bit 與 512 bit 走不同的狀態；原最後一拍放不下時多送一拍。"},
        ],
    },

    "tx_stream_buffer": {
        "intro": (
            "每個 SIF TX 一份。`u_axis_tx_buffer` 是雙時脈 FIFO（HIF → SIF），本層邏輯依寫入端水位判斷 almost full / "
            "almost empty：第一次到 almost full 時設 `afull_seen` 開始輸出（預填），並以遲滯產生 pause 請求。"
        ),
        "default": "門檻・預填・pause 遲滯<br/>afull_seen",
    },

    "sensor_tx_pkt_proc": {
        "intro": "整個 HSB 一份。每個 host 埠去掉 54 byte header 與 4 byte ICRC，再依 BTH dest QP[8:1] 分給對應的 SIF TX。",
        "default": "demux<br/>QP[8:1] == i + 1",
        "modes": {"gen_stx_pre_proc": "每個 host 埠 × NUM_HOST"},
    },
}


# Colour of a block by what the module does (first matching rule wins). The double frame, not
# the colour, says that a module has instances of its own.
CATEGORIES = [
    ("時間・同步・reset", "#fbe7d3", "#b5651d",
     r"^(ptp_\w+|dpll|moving_avg|\w*sync\w*|\w*cdc\w*|reset_\w+|edge_to_pulse|i2s_clk_gen)$"),
    ("周邊介面", "#ece4f7", "#6b4c9a",
     r"^(i2c\w*|spi\w*|uart\w*|i2s_\w+|imu|cam|ctrl_bus_evt_\w+|delayed_io_ctrl_fsm)$"),
    ("控制・暫存器（APB）", "#e6f3dc", "#4f7f2f",
     r"^(\w*apb\w*|glb_ctrl_top|sys_init|eeprom_info|ecb_rdwr_ctrl|reg_fifo)$"),
    ("緩衝・記憶體", "#dcf2ee", "#2f7d73",
     r"^(axis_buffer\w*|sc_fifo|dc_fifo_\w+|dp_ram|axis_reg)$"),
    ("測試・資料產生", "#f0f0f0", "#777777",
     r"^(data_gen|lfsr_hc|prbs_lfsr_hc|axis_checker)$"),
    ("封包資料路徑", "#dfeafa", "#3d5f8f", r".*"),
]
