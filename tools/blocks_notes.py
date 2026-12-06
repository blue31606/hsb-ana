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
            {"title": "header FSM", "slug": "fsm", "file": "dp_pkt_fsm",
             "text": "一個 FSM 服務所有 VP 與 host 埠。IDLE 時 rrarb 選出 VP；LOAD_STS 到 CALC 逐拍讀這個 VP 的設定 "
                     "word 並算出位址與 header 欄位；到 `fsm_cnt_target` 時做 commit 握手，同時啟動 `dp_pkt`（payload）"
                     "與 `dp_pkt_hdr`（header）；STORE 回寫狀態 RAM；HDR_WAIT 等共用的 header 產生器空下來。中間封包只讀 "
                     "7 個 word，而且 commit 可以等上一包快送完時才發生，所以 header 計算與上一包的傳送重疊"
                     "。紅色是 preempt："
                     "有 frame 結束待送時放棄資料封包的計算，改送 metadata。"},
            {"title": "header 組裝", "slug": "header", "file": "dp_pkt_header",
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
            {"title": "排程與設定 RAM", "slug": "prog", "file": "packetizer_prog",
             "text": "排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定"
                     "這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出"
                     "單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 "
                     "`PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 "
                     "[packetizer_raw10](@/timing/packetizer_raw10.svg)。"},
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
            {"title": "VLAN 插入", "slug": "vlan", "file": "eth_pkt_vlan",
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


# Detail diagrams for library modules (drawn in blocks_detail.py). Modules without instances of
# their own get a page in lib/ because of these.
LIB_DETAILS = {
    "axis_reg": ("skid", "skid", "axis_reg_skid",
                 "一級 AXIS 暫存。`SKID = 1`（預設）時有兩格：輸出暫存 `r` 卡住時，上游在同一拍已經送出的 beat 由 `sr` 接住，"
                 "`tready` 下一拍才降下來，所以 `tready` 也是暫存器輸出，下游的 ready 不會一路組合傳到上游；`r` 送出時從 `sr` 補回，"
                 "輸出沒有空拍。`SKID = 0` 時只有一格，`tready` 直接由下游 ready 組合而成。"),
    "rrarb": ("grant 規則", "grant", "arb_lock",
              "上一拍的持有者 req 還在就繼續給它；不在且 `idle` 時才挑新的：round-robin 從 `ptr` 起找第一個 req（8 個一組分層搜尋），"
              "`ptr` 移到這次 grant 的下一個。何時算 `idle` 由使用端決定。"),
    "priority_arb": ("grant 規則", "grant", "arb_lock",
                     "與 `rrarb` 同樣的 lock 規則，挑新的時取 index 最小的 req。"),
    "axis_arb": ("封包仲裁", "arb", "axis_arb_pkt",
                 "每一路可選一級輸入暫存，`pkt_active` 讓仲裁器只在封包之間換人，選中的那一路經輸出 skid 暫存送出，並帶出來源 index。"),
    "axis_buffer": ("路徑與 WAIT2SEND", "path", "axis_buffer_path",
                    "寬度只在兩端轉換（輸入端放寬、輸出端縮窄），中間 FIFO 可單時脈或跨時脈；`WAIT2SEND` 用寫入與讀出兩端的封包計數判斷"
                    "FIFO 裡有沒有完整封包。"),
    "virtual_port": ("選段與閘控", "flow", "virtual_port_flow",
                     "從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO；輸出 `tvalid` 要等 FIFO 夠一包、下游正在取，"
                     "或已有 frame 結尾時才放行，所以 `dp_pkt_top` 取一包時不會斷流。"),
    "axis_remove": ("VLAN 移除", "vlan", "axis_remove_vlan",
                    "`rx_parser` 用它去掉 byte 12–15 的 VLAN tag：每個封包在第一拍決定要不要移除，之後的資料整體提前 4 byte，"
                    "原最後一拍放不下時多送一拍。插入的對應機制見 `eth_pkt` 的 VLAN 細節圖。"),
}
for _m, (_title, _slug, _file, _text) in LIB_DETAILS.items():
    NOTES.setdefault(_m, {}).setdefault("details", []).append(
        {"title": _title, "slug": _slug, "file": _file, "text": _text})

# What each module's own logic block does (shown on its page; "detail" = slug of the detail page
# that explains it). The block named by "default" is keyed "default".
LOGIC_DESC = {
    ("HOLOLINK_top", "default"): "頂層自己的 always / assign：`init_done` 閘控（初始化完成前擋住部分輸出）、裝置 MAC / IP 位址的組合，"
                                 "以及把各 SIF TX 的 pause 請求合併成每個 host 埠一個。",
    ("dp_pkt_top", "fsm"): "detail:fsm",
    ("dp_pkt_top", "stitch"): "detail:header",
    ("dp_pkt_top", "sts"): "每個 VP 一筆、89 bit 的**狀態 RAM**（分散式 RAM，`sts_ram[N_INPT]`，[L305–L330](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L305-L330)），記住這個 VP 送到哪裡了。"
                           "header FSM 在 IDLE 選出 VP 後，下一拍以 VP 編號讀出（`sts_ram_rden`）；在 STORE 把算好的下一個狀態寫回（`sts_ram_wren`）。"
                           "欄位見下表（讀出 `sts_ram_data` [L405–L413](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L405-L413)、寫回 `sts_ram_wrdata` [L415–L423](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L415-L423)）。"
                           "`vaddr` 以 128 byte page 為單位，是這個 VP 下一包要寫進 host buffer 的位置；"
                           "新 frame（bit 3 = 0）時 FSM 不用 `vaddr`，改從設定 RAM 算 buffer 起點；frame 結束送 metadata（imm 封包）時 `buf_ptr` 換到下一個 buffer、`frame_num` 加一。"
                           "reset 清 0，所以每個 VP 的第一包一定是新 frame。",
    ("dp_pkt_top", "crcram"): "每個 VP 一筆 32 bit 的 **frame CRC 中間值**（`crc_ram[N_INPT]`，[L332–L353](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L332-L353)）。"
                              "CRC 涵蓋整個 frame 的 payload，但 frame 被切成很多個封包、而且不同 VP 的封包交錯送出，所以每個 VP 的進度要存起來。"
                              "流程：header FSM 啟動一個封包時，`dp_pkt` 以 `crc_idx`（這個 VP）讀出存著的 CRC 當起始值——新 frame 時改用全 1"
                              "（`crc_in = is_new ? '1 : crc_ram_data`，[L1041](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1041)）；封包送完時 `dp_pkt` 回報 `crc_valid`，"
                              "把算到這一包為止的 CRC（`crc_out`）寫回同一格（[L816](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L816)、[L920](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L920)）。"
                              "frame 最後送 metadata 時讀出最終值，與暫存器 `dp_pkt_crc_xor` 做 XOR 成 `frame_crc`（[L1015](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1015)），放進 metadata 讓 host 檢查資料完整。",
    ("dp_pkt_top", "ethram"): "每個 VP 一筆的 **Ethernet / IPv4 / UDP 標頭快取**（`eth_ram[N_INPT]`，[L355–L378](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L355-L378)），欄位見下表（[L530–L540](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L530-L540)）。"
                              "目的 MAC、IP、UDP 埠與 VLAN 是設定 RAM 的內容，IPv4 header checksum 由加法樹算出（[L1188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1188)）；"
                              "header FSM 只在 frame 第一包把整段設定讀完、算好 checksum，"
                              "在 CALC 狀態的 `fsm_cnt` = 17 那拍寫進 Eth RAM（[L921](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L921)）；同一個 frame 的中間封包只讀前 7 個設定 word，"
                              "MAC / IP / UDP / checksum / VLAN 直接從這裡讀出（FSM 不在 IDLE 時持續讀，[L926](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L926)）。"
                              "例外：單包模式（`md_disable`）送 imm 封包時保留舊的 checksum。",
    ("packetizer_top", "fsm"): "detail:prog",
    ("packetizer_top", "rx"): "接收 SIF 的 beat：偵測 frame 的第一拍（SOF）、追蹤 `pkt_active` 與 `last_buf`（已進入 VP 的 frame 結尾數），"
                              "VP FIFO 快滿時拉低 `pack_tready` 停止讀入。",
    ("packetizer", "hist"): "detail:prog",
    ("packetizer", "ram"): "detail:prog",
    ("virtual_port", "wr"): "detail:flow",
    ("virtual_port", "gate"): "detail:flow",
    ("rx_parser", "cls"): "從封包開頭（`axis_to_vec` 取前 58 byte）抽出 Ethernet、VLAN、IPv4、UDP、BTH 欄位，計算 IPv4 header checksum，"
                          "把封包分類成 `is_stx`（感測器 TX）、`is_ls`（控制）、`is_ptp`、`is_btx`（bridge）等旗標，寫進 metadata FIFO。",
    ("rx_parser", "rd"): "讀出控制：metadata FIFO 有資料（`hdr_ready`）時讀一筆（`hdr_rden`），依分類把資料 FIFO 的封包送往對應的出口"
                         "（`rx_ls_parser`、PTP、`sensor_tx_pkt_proc`、bridge、`eth_pkt`）。",
    ("rx_parser", "default"): "本模組的暫存器讀寫與統計計數器（各類封包數、錯誤數等）。",
    ("eth_pkt", "default"): "Data Plane 封包間隔控制、MAC 逾時偵測與統計計數。",
    ("tx_stream_buffer", "default"): "緩衝門檻、預填與 pause 遲滯：FIFO 高於門檻時發出 pause 請求，低於下限才解除（`afull_seen`）。",
    ("sensor_tx_pkt_proc", "default"): "依 BTH 的目的 QP 分流：`QP[8:1] == i + 1` 的封包送往第 i 個感測器 TX。",
}



# Explanations of each module's own always / assign logic (the yellow hexagon) for modules
# whose logic is not split into named blocks: shown at the top of <module>-logic.md.
LOGIC_DESC.update({
    ('apb_ff', "default"): '把暫存一拍的 APB 請求（`apb_m2s_q`）逐欄位接到輸出 `o_apb_m2s`：`psel`、`penable`、`paddr`、`pwdata`、`pwrite` 都晚一拍送出，用來切斷 APB 匯流排上的長組合路徑。回應方向（`s2m`）在暫存器那段處理，這裡只做請求側的輸出接線。',
    ('apb_intc_top', "default"): '兩件事。(1) APB 逾時看門狗：`penable` 拉起後 `err_wd_cnt` 每拍加一，數到 256（`err_wd_cnt[8]`）時 `apb_timeout` 成立並停止計數；這個旗標送到每一個 `apb_switch`；逾時時 `apb_switch` 以錯誤結束該筆存取。請求結束後計數清零。(2) 外部 APB 埠的打包：把 `N_EXT_APB` 個外接從端的 `psel` 拉成輸出向量 `o_apb_psel`，並把外部送回的 `pready`、`prdata`、`pserr` 組回內部的 `apb_s2m_ext` 結構；沒有外接埠的設定下 `o_apb_psel` 固定為 0。',
    ('apb_switch', "default"): 'APB 一對多（以及可選的多對一）交換。目標從端由位址高位決定：`apb_sidx = paddr[W_OFSET+W_SW-1:W_OFSET]`，超出 `N_SPORT` 時不選任何從端；送給從端的 `paddr` 只保留低 `W_OFSET` 位。有多個主端時由 `rrarb_inst` 輪流授權（`apb_midx`），單主端時固定為 0。暫存版本的狀態機：IDLE 看到授權的 `psel` 就鎖存位址與資料並選中從端 → REQUESTED 拉 `penable` 等 `pready`（或逾時 / 主端放棄）→ 清掉輸出 → DELAY 等 10 拍再回 IDLE（讓同一主端有時間排下一筆，維持仲裁）。回應方向把選中從端的 `pready` / `prdata` / `pserr` 送回；`i_apb_timeout` 時強制回 `pready`、`pserr` 與讀值 `0xBADADD12`。',
    ('arp_ping_pkt_proc', "default"): '把裝置 MAC 位址 `i_dev_mac_addr` 逐 host 埠打一拍成 `dev_mac_addr`，給 ARP / ICMP 回覆封包的 header 使用（回覆封包的來源 MAC 就是本裝置的 MAC）。其餘的封包判斷與回覆邏輯在本模組的子模組中。',
    ('axis_arb', "default"): '`pkt_active` 記住「目前得到授權的輸入正在送一個封包」：授權輸入（`gnt_idx`）有 `tvalid` 就設 1，看到同一輸入的 `tlast` 就清 0。這個旗標送回仲裁器（rrarb / priority_arb）當 idle 的反相，讓授權在封包中途不會被換掉——仲裁以封包為單位，而不是以 beat 為單位。',
    ('axis_buffer', "default"): '這段是 axis_buffer 的封包計數與延遲控制。(1) `gbx_axis_tkcnt` 把 gearbox 輸出的 `tkeep` 轉成「最後一個有效 byte 的索引」，跟資料一起存進 FIFO；讀出端再把 `reg_axis_tkcnt` 還原成連續的 `reg_axis_tkeep`（索引以下全 1）——FIFO 裡只存索引，省寬度。(2) 寫入端每寫完一個封包，封包計數（Gray code）`in_pkt_cnt_gray` 打一拍成 `in_pkt_cnt_gray_r` 送到 `u_pkt_cnt_sync` 跨到讀出端；讀出端比較同步後的計數與自己的 `out_pkt_cnt_gray_nxt`，不同就表示有完整封包可讀（`packet_available`），所以輸出一律是整包。(3) `wait_latency` / `latency_cnt`：FIFO 空或剛送完一包時進入等待，計數到 `LATENCY_CNT` 才再開始讀；之後的封包用 `latency_buffer` 存下的偏移（`latency_offset_out`）接續，讓封包之間保持固定延遲。',
    ('axis_buffer_tx', "default"): 'TX 方向的封包緩衝控制（與 axis_buffer 類似但較簡化）。(1) `gbx_axis_tkcnt` 把 `tkeep` 壓成最後有效 byte 的索引存進 FIFO，讀出時 `reg_axis_tkeep` 還原。(2) 寫入端每寫完一個封包（FIFO 寫入的最後一拍）送一個 `in_pkt_done` 脈衝到讀出端；讀出端以 `pkt_cnt` 記錄 FIFO 中的完整封包數（收到加一、送完減一）。(3) `WAIT2SEND` 模式下只有 `pkt_cnt` 大於 0（或這拍剛收到一包）時 `clear_to_send` 才成立；不啟用時永遠可送。`cdc_tvalid_hold` 在下游沒接受時把 `tvalid` 保持到下一拍。',
    ('axis_checker', "default"): '逐封包計算 byte 數：每個成交的 beat（`tvalid && tready`）把 `tkeep` 裡 1 的個數加進 `byte_count`，遇到 `tlast` 時清為 0 重新開始。`byte_count_nxt` 是加上本拍之後的值，供檢查邏輯在 `tlast` 那拍比對封包長度。只用在模擬 / 除錯檢查。',
    ('axis_drop_tail', "default"): '把每個封包最後 `DROP_BYTES` 個 byte（例如 FCS）去掉。資料先經 `DROP_CYCLES` 級管線延遲（`reg_axis_*`），等到看到輸入的 `tlast` 時就知道尾端在哪：用輸入 `tkeep` 右移 `DROP_MOD` 算出新的最後一拍 `tkeep`（`tkeep_calc`），並由 `tlast_seen` 的移位樣式決定輸出 `tlast` 提早落在哪一拍。若要去掉的 byte 剛好佔滿一整拍（`drop_full_cycle`），那一拍的 `tvalid` 被拿掉，`tlast` 移到前一拍並改用 `tkeep_remaining`。前一包的 `tlast` 還在管線裡時又來新包的 `tlast`，就先記成 `tlast_pending` / `tkeep_pending`，等前一包離開再處理，所以背對背的短封包也正確。',
    ('axis_ftr', "default"): '決定要附加在封包尾端的 footer 位元組怎麼對齊。最後一個 beat（`tlast`）且 `i_ftr_en` 時，footer 依該 beat 已用的 byte 數 `idx` 左移 `idx×8` bit，接在資料後面；若同一 beat 放不下，狀態機進 `APPEND_FTR`，下一拍再把剩下的部分右移 `r_idx×8` bit 送出（多出一個 beat）。',
    ('axis_hdr', "default"): '在封包前面插入 header 的控制。封包第一拍（`i_axis_rx_tvalid && !is_packet`）時把 `i_hdr` 鎖進 `hdr`，並把 `is_packet` 設起來直到該包的 `tlast` 被接受；`r_axis_tuser` 在 FSM 啟動時取第一拍的 `tuser`。`append_state` 在下游 ready 時前進，`cnt` 計算目前送到 header 的第幾拍（回 IDLE 時清 0）。因為 header 讓資料往後錯位，原封包的 `tlast` 可能落在多出來的一拍：在非 HDR / IDLE 狀態看到輸入 `tlast` 就設 `tlast_flag`，並把錯位後的最後一拍 `tkeep`（`tkeep_final` 的上半）存在 `r_tkeep`，供多出的尾拍使用。',
    ('axis_insert', "default"): '在封包的固定位置（`BIT_OFFSET`）插入 `i_insert_data`。上一拍資料存在 `r_axis_tdata`，輸出每拍依 `data_state` 選一種拼法：`S_DATA` 原樣通過；`S_DATA_INSERT` 是插入點所在的那拍（插入值的前段接在原資料前 `BIT_OFFSET` bit 之後）；插入值很長時 `S_INSERT_FULL` 送整拍插入值、`S_INSERT_LAST` 送插入值的尾段接新資料；之後原資料整體往後錯位，用 `S_REG_DATA`（本拍低位接上拍高位）拼接；插入值完全落在一拍內時用 `S_DATA_INSERT_DATA`（原資料-插入值-原資料）。未致能（`effective_enable` 為 0）時整包原樣通過。',
    ('axis_mask', "default"): '對封包開頭的前 `MASK_CYCLES` 拍套用遮罩：`STATE_MASK` 時每拍把 `i_mask` 的第 `cnt` 段依參數 `OP` 做 OR / AND / XOR 到 `tdata`，`cnt` 每拍加一；數完後（封包還沒結束）進 `STATE_SEND` 原樣通過，看到 `tlast` 回 `STATE_MASK` 並把 `cnt` 清 0，等下一個封包。`i_mask_en` 為 0 時完全不改資料。常用來改寫 header 欄位（例如把某些位元強制成固定值）。',
    ('axis_reg', "default"): 'AXI-Stream 暫存級，`SKID` 參數決定是否帶 skid buffer。`load`（下游 ready 或輸出暫存器是空的）時把輸入載入輸出暫存器 `r_axis_*`；下游不 ready 而上游又送來一拍時，若有 skid，就把這一拍存進 `sr_axis_*`、`skid` 設 1、對上游的 ready 拉低；之後一能載入就先送 skid 裡的那拍。如此 ready 在上下游間也被打斷一拍，時序路徑不會穿過整條管線，又不丟資料。細節圖見 [skid buffer](@/lib/axis_reg-skid.md)。',
    ('axis_remove', "default"): '從封包固定位置（`BIT_OFFSET`）移除 `REMOVE_WIDTH` bit（例如 VLAN tag）。輸入資料經 `R_CYCLES` 級暫存（`r_axis_tdata[]`），輸出每拍依 `data_state` 拼接：移除點之前原樣（`S_REG_FILL`），移除點所在那拍把前段接上後段（`S_REG_FIRST`，封裝型用 `S_REG_FIRST_ENCAP`），之後每拍都是「本拍低位 + 上拍高位」往前補齊（`S_REG_STEADY`），封包結束時可能少一拍（`S_REG_LAST` / `S_REG_EMPTY`）。被移除的內容存在 `r_removed_data` 輸出成 `o_removed_data`（例如取出的 VLAN TCI），未致能時清 0。',
    ('axis_to_vec', "default"): '把一個 AXI-Stream 封包收成一個寬向量。第 `cnt` 拍的資料寫進 `data_buffer[cnt]`，`byte_cnt` 累加 `tkeep` 的 1 數。狀態機：`A2V_IDLE` 收資料；收滿 `D_CYCLES` 拍或看到 `tlast` 時，向量完成並拉 `o_valid`——`A2V_WAIT`（滿了但封包還沒完）或 `A2V_HOLD`（封包結束，等使用端）；使用端處理完回 `i_done` 後清除 buffer 回 IDLE；若使用端在封包還沒結束時就 done，進 `A2V_DONE` 丟掉其餘 beat 直到 `tlast`。封包短到第一拍就是 `tlast` 且 `i_done` 已成立時走 `early_pkt` 捷徑。`o_busy` 表示向量還沒被消化。',
    ('bootp', "default"): '開機時主動宣告自己、並取得 IP 位址。狀態機：`i_init` 後進 BOOTP_REQ，觸發 `bootp_to_axis`（以及帶廠商資訊的 `bootp_vend_to_axis`）送出一個 BOOTP request，依序對每個 host 埠各送一次（`out_host_idx` 輪流）；BOOTP_WAIT 等送完；所有埠都送過後在 BOOTP_RPT 等待，直到 PTP 同步事件（`ptp_sync_vld`，約每秒一次）才再送一輪，同時 `psn` 加一——所以 BOOTP request 也充當週期性的廣播宣告。request 內容（`axis_data`）包含裝置 MAC、目前 IP、每個埠的封包計數 `pkt_cnt` 等。IP 位址 `ciaddr` 的來源：收到 BOOTP reply（opcode 2）時採用 reply 中的 ciaddr；或 EEPROM 讀到有效 IP 時（上升沿），各埠取 EEPROM IP 加上埠號。輸出的 host MAC / IP 固定為全 1（廣播），UDP port 固定 12267 / 12268，payload 長度固定 0x12C。',
    ('bridge_pkt_proc', "default"): 'bridge 模式的本層邏輯，分四部分。(1) host 端目的地查詢：每個 host 埠封包第一拍時發 `mac_req`，把目的 MAC 送 CAM 查詢（`o_mac_addr`）；CAM 回應前若封包已結束（或是單拍封包）就拉低 `hif_axis_tready` 反壓，等回應（`i_dest_val` 上升）才放行。查到的 `dest_info` 若是廣播，只有 `ctrl_reg[0]` 中該埠允許廣播時才送，否則清 0（丟棄）。(2) 輸出仲裁：sensor 與 host 兩組 rrarb 的授權合成 `gnt_idx`（host 優先覆蓋），`sif_tx_busy` / `hif_tx_busy` 記錄各輸出埠是否正在被一個封包佔用，封包結束（`tx_eop`）時清除；host buffer 讀出時用 `dest_buf_rd_active` 從 `dest_buffer` 取出該包的目的地。(3) PTP 駐留時間（transparent clock）：host 側在收到 Sync 時開始計時 `hif_res_time`，SIF 送出 PTP 封包時停止，乘上 `default_inc` 得到 `hif_correction_val`；SIF 側 `sif_res_time` 對 Delay_Req 做相同處理，結果用來修正 PTP 的 correctionField。(4) `r_sif_gnt` 把 SIF 授權延遲 `IS_PTP_DEL` 拍，對齊 `ptp_del_req_buffer` 的判斷結果；狀態暫存器目前固定為 0。',
    ('cam', "default"): '小型 CAM（內容定址記憶體）。查詢是組合邏輯：逐一比對每個有效項目（`VALID_IDX` 位元為 1）的 key 與 `i_key`，命中就給出 `match_val` 與項目編號 `match_idx`（多個命中時取最後一個）；結果打一拍後輸出成 `o_data_val` 與 `o_data`。寫入（`i_wr`）也打一拍：若找得到空位（`empty_val`）且 key 不存在（`!match_val_reg`），把 `{valid, data, key}` 寫進空位；key 已存在就不寫（不更新）。`i_del` 且命中時把該項目清 0。容量由 `DEPTH` 決定，滿了之後新的 key 不會被寫入。',
    ('cdc_reset_handshake', "default"): '讓跨時脈元件的兩端都確定對方已離開 reset 才開始動作的四步握手。目的端離開 reset 後、看不到來源端 ready 時先送 `dest_ack`；來源端（經同步）看到 ack 就送 `src_ready`；目的端看到 `src_ready` 時設 `dest_ready`（= `o_dst_init_done`）並收回 ack；來源端看到 `dest_ready` 後收回 `src_ready`，並得到自己的 init_done。`src_gate` / `dest_gate` 確保每個步驟只做一次。`dc_fifo_generic`、`pulse_sync` 等以它的 init_done 作為開始動作的條件。',
    ('ctrl_bus_evt_fsm', "default"): '事件觸發的 APB 指令序列器：某個事件發生時，自動執行預先寫在 `u_config_ram` 裡的一段 APB 讀寫程式。(1) 事件排程：事件向量先進 `u_reg_fifo`；取出一筆後交給 `u_priority_arb` 依優先權逐一授權，`mask` 累積已服務的事件，全部服務完（且 FSM 閒置）才彈出 FIFO。(2) 指令執行（`evt_state`）：SET_ADDR 以事件編號為位址讀 RAM，得到這個事件程式的起始指標（LD_PTR / JUMP）；LD_CMD 讀一個命令字，其中每 2 bit 是一條指令的 opcode（最多 16 條為一組，`seq` 計數）；每條指令依序讀 APB 位址（LD_ADDR，位址全 1 表示程式結束 → APB_DONE）、資料（LD_DATA）、遮罩（LD_MASK），再發 APB 存取（APB_WAIT 等 `pready`）。opcode 有 WRITE（寫入）、READ（讀回並保存）、POLL（反覆讀，直到 `讀值 & 遮罩 == 資料` 才往下，`cnt` 控制重試）與 NOP。(3) 逾時：FSM 不在 IDLE 的時間超過 `i_timeout` 拍就中止回 IDLE，並記下是哪個事件逾時（`evt_vec_timeout`）；APB 回 `pserr` 時同樣中止並報 `o_error`。',
    ('ctrl_bus_evt_int', "default"): '把外部事件訊號（GPIO 等）轉成送給 host 的中斷封包。`evt_vec_sync` 是經過 glitch filter 同步後的事件向量；每個 bit 依設定只偵測上升沿、下降沿或兩者（`rising_mask` / `falling_mask`），偵測到時拉一拍 `int_det` 並把 `int_active` 設起——在軟體清除（`clear_event_mask` 的上升沿）之前同一個 bit 不會重複觸發。有任何事件且 FIFO 未滿就把事件向量寫進 `u_ctrl_evt_fifo`；`int_det & apb_interrupt_en` 另外送給 APB 中斷。讀出狀態機：FIFO 不空時讀一筆（IDLE → TRIG），觸發 `int_to_axis` 送出一個 18 byte 的事件封包，依序對每個 host 埠各送一次（XFER 等送完再換下一埠），全部送完回 IDLE。',
    ('data_gen', "default"): '測試資料產生器的狀態機（`i_sif_clk`）。IDLE：在 PPS 同步模式下等 `pps` 且已致能才開始，否則等致能位元的上升沿。GEN_DATA：用 `output_div_cnt` 累加 `output_div` 做速率分頻——累加器最高位翻轉（`div_msb != div_msb_r`）時才送一拍（`output_ena`），每送一拍 `data_gen_counter` 加 `W_KEEP` byte；計數達 `data_gen_size` 且非連續模式時送 `tlast` 進 DONE；致能被關掉時也立即送 `tlast` 收尾。DONE 等下游接受後回 IDLE。PRBS 模式下 `crc`（31 bit LFSR，種子 `prbs_seed`，在致能上升沿載入）每送一拍前進一次，輸出取 `crc_next` 的反相當資料；`tkeep` 在送資料時全 1，`tuser` 固定 0。',
    ('data_sync', "default"): '每一個 bit 一條 `SYNC_DEPTH` 級的移位暫存器（`filter_pipe`），輸出取最後一級：標準的多級正反器同步器，給慢變化的單 bit 準靜態訊號跨時脈用。依參數有同步 reset 與非同步 reset 兩種寫法，reset 值是 `RESET_VALUE`。多 bit 值經過時各 bit 可能在不同拍到達。',
    ('dc_fifo_generic', "default"): '雙時脈 FIFO 的指標與旗標邏輯。寫入端：`wr_en = wr & ~full`（且 init_done）時寫 `lut_mem[wr_ptr]`，二進位指標 `wr_bin` 與 Gray 指標 `wr_gray` 同時前進；讀出端同理，`rd_en` 時讀出 `dout`，下一拍 `dval`。Gray 指標經 `wr_ptr_sync_inst` / `rd_ptr_sync_inst` 同步到對方時脈，再以 XOR 還原成二進位（`rd_bin_wrsync`、`wr_bin_rdsync`）算出各自看到的數量 `wrcount` / `rdcount`。`full` / `afull` / `empty` / `aempty` 都是暫存器輸出，用「下一拍的數量」加上本拍是否還在讀寫提前算好；對方的指標是經同步器延遲後的值。`over` / `under` 標出在滿 / 空時的寫入 / 讀取請求。reset 有同步與非同步兩種寫法。',
    ('dp_pkt', "default"): 'dp_pkt 的封包長度控制與 CRC 接力。(1) 每次 `i_pkt_len_en`（header FSM 決定好要送哪個 VP、送多長）時鎖存授權輸入 `gnt_idx` 與 `pkt_len`，`pkt_active` 拉起，開始從該輸入搬資料；`pkt_cnt` 每拍加一，數到 `pkt_len` 就結束這個封包。(2) 來源資料比預定長度早結束（輸入 `tlast` 先到）時，剩下的拍數用 padding 補滿（`pkt_pad`，不再對上游 ready），並記下 `sif_tlast` 給上層、`unsync` 與補了幾拍（`unsync_cnt`），表示這個 frame 與封包邊界沒對齊。(3) CRC 是跨封包接力計算的：開始一個封包時先載入上次存下的該 VP CRC（`i_crc`，`crc_ld` 延遲兩拍等索引就緒），之後每個非 padding 的有效 beat 用 `frame_crc_inst` 前進；`o_crc` / `o_crc_idx` / `o_crc_valid` 把結果寫回該 VP 的狀態，供下一個封包接續。',
    ('dp_pkt_hdr', "default"): '把封包 header 以 AXI-Stream 送出（header 在資料之前）。依 `i_header_type` 選擇 header 內容與長度：`000` RoCE header；`?01` CoE header；`010` metadata + 立即值（`i_wr_imm`）+ RoCE header；`?11` metadata + CoE header；`100` 立即值 + RoCE header（WRITE with IMM）。每種型式有固定的拍數（`HDR_xx_CYCLES`）與最後一拍 `tkeep`（`HDR_xx_TKEEP`）。`i_trigger` 上升沿啟動：AXI_SEND 每拍送 `hdr` 的第 `cnt` 段，下游 ready 才前進，`is_last` 依型式判斷倒數第二拍以便下一拍拉 `tlast`；AXI_LAST 送完回 IDLE。`tuser` 在觸發時取 `i_tuser`，整個 header 期間保持。',
    ('dp_pkt_ts', "default"): 'PTP 時間戳的收集與分配。多個來源的時間戳先排進 `u_reg_fifo`；FIFO 不空時取出一筆，把它的請求位元（`req`）交給 `u_priority_arb`，依優先權逐一服務：每次授權（`gnt`）就把時間戳寫進 `u_dp_ram` 中該輸入的位置（`ram_wr_addr = gnt_idx`）並清掉該請求，全部服務完才彈出 FIFO。RAM 每個輸入有兩格（ping-pong）：`wr_ptr[j]` 每寫一次前進，讀取端（`i_ram_rd`、`i_ptp_sel` 指定輸入）用 `rd_ptr[j]` 前進，兩個指標的最低位（`lsb_wr` / `lsb_rd`）組成 RAM 位址，讓寫入與讀出可以交錯而不覆蓋。',
    ('dp_ram', "default"): '雙埠 RAM 的行為模型，依參數選三種記憶體樣式（`lut_mem` 分散式、`blk_mem` block RAM、`mem` 一般）與兩種結構：TDP（真雙埠，A、B 各自時脈、各自可寫）或 SDP（簡單雙埠，A 寫、B 讀，同用 `clk_a`）。每個埠在 `en` 時讀出（read-first：同拍寫入時讀到舊值），寫入由 `we` 控制；讀出延遲一拍（`rd_data_*` 暫存）。',
    ('dpll', "default"): '數位 PLL 的迴路濾波器（PI 控制器）。輸入是相位誤差 `i_pd`；比例路徑把誤差算術右移 `cfg_gain_1` 位（`g1_pd`），積分路徑右移 `cfg_gain_2` 位後累加到 `acc_g2_pd`。兩者相加成頻率調整量 `o_fa`（比例 + 積分），在 `i_pd_vld` 後兩拍輸出並拉 `o_fa_vld`。`cfg_gain_x_en` 為 0 時對應路徑輸出 0（關閉積分時累加器也被清 0）。增益是 2 的冪次，用移位實作，不需乘法器。',
    ('ecb_rdwr_ctrl', "default"): 'ECB（Ethernet Control Bus）命令的解碼與執行：host 用 UDP（或 RoCE WRITE）封包送來「APB 位址 + 資料」對，FPGA 逐對執行 APB 讀寫，再回一個回應封包。(1) header 解碼（DCD_HDR）：逐 byte 計數，取出 host 的 MAC（byte 6–11）、IP（26–29）、UDP port（34–37，ECB 與 RoCE 兩種情況下 host / device 的 port 方向相反）、UDP 長度（38–39），以及 ECB 命令、旗標、序號（一般 ECB 在 byte 42–45，RoCE 封裝在 54–57，因為前面多了 BTH）。由 UDP 長度扣掉 header 算出這個封包帶幾對位址 / 資料（`total_pairs`）。(2) DCD_CHK_HDR 檢查命令與序號：序號不連續或命令不合法時不執行，直接回錯誤回應（DCD_FLUSH 丟掉其餘資料）；正確則記下序號。(3) DCD_DATA 每 8 byte 取一對：前 4 byte 是 `cmd_addr`、後 4 byte 是寫入資料 `cmd_dout`；DCD_WAIT 透過 `u_apb_ctrl_sync` 發 `apb_send_cmd` 跨到 APB 時脈執行，等 `apb_cmd_done` 回來；DCD_WAIT_STATUS 看是否出錯，若是區塊命令（`ecb_block`）且還有下一對就繼續，否則觸發回應。(4) 回應：`ecb_to_axis_roce_hdr`（RoCE 時）與 `ecb_to_axis_rdresp` 組出回應封包，讀命令帶回讀到的資料 `cmd_rddata`；APB 的讀值也經 `u_axis_buffer` 暫存。輸出的 host MAC / IP / port 與 `o_pld_len` 用來填回應封包的 header。',
    ('eeprom_info', "default"): '開機時透過 I2C 從板上 EEPROM 讀出板資訊。讀取期間（`state != SEQ_DONE`）APB 主端由本模組的 `eth_apb_m2s` 控制，讀完才交還給系統（`sys_apb_m2s`）。每次 APB 讀回成功（`penable && pready`）時，依目前讀到的 EEPROM byte 位置 `byte_cntr` 把資料（小端序，逐 byte 反轉）放進對應欄位：0x14–0x27 是 `board_version`（20 byte），0x3C 是 `ip_addr`，0x40 的值等於 0x17 時 `ip_addr_vld` 才成立，0x44–0x49 是 `mac_addr`，0x4A–0x50 是 `board_sn`。未讀到前各欄位用 reset 預設值（例如 MAC `CA:FE:C0:FF:EE:00`）。`eeprom_crc_err` 在 EEPROM 內容的 CRC 檢查不為 0 時成立。',
    ('i2c', "default"): 'I2C 位元組層控制器（一次一個 byte）。時脈：`clk_div_cnt` 分頻產生 `tick`，每個 I2C 位元分成四相（`pcnt` 0–3），SCL 在第 1、3 相改變，SDA 在 tick 時更新，所以 SDA 永遠在 SCL 為低時切換。狀態機 IDLE 依命令（`start` / `read` / `write` / `stop`）進 START、RESTART（已在 busy 中又要 start）、WRITE、READ 或 STOP；WRITE / READ 以 `idx` 從第 7 位數到第 0 位，每位元四相，讀取時在每位元取樣 `sda_i` 存入 `dout_r`；之後進 ACK（讀取時可選 ACK_STRETCH 延長）——寫入時取樣從端的 ACK 成 `ack_out`，讀取時送出 `ack_in`。從端拉住 SCL（clock stretching，`scl_oen && !scl_i`）時分頻計數暫停。`timeout_cnt` 在 SDA / SCL 被拉低或 busy 時累加，達到 `i2c_scl_timeout` 就設 arbitration lost（`al`），立即回 IDLE。',
    ('i2c_ctrl_fsm', "default"): 'I2C 交易層：把軟體寫在 data buffer 裡的一筆交易（裝置位址、要寫的 byte 數、要讀的 byte 數）拆成一連串 byte 命令交給 `i2c_ctrl_byte_inst`。`ctrl_reg[0][0]` 且 `i_start` 時開始：先送裝置位址（10 bit 位址多一個 `I2C_10b_DEV_ADDR`），寫 `num_wr_bytes` 個 byte；若還要讀，送 repeated start + 位址（`I2C_RS_DEV_ADDR`），再讀 `num_rd_bytes` 個 byte，最後一個讀取 byte 回 NACK（`ack_in`）並送 STOP。狀態只在 byte 層回報完成（`ack_rise`）時前進；寫入時從端 NACK 進 `I2C_PERI_NACK` 記錄錯誤並結束，arbitration lost 直接到 DONE。可連續做 `num_trans` 筆交易。讀回的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`）；交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 讀寫。`o_busy` 同時放在狀態暫存器 bit 0。',
    ('m_apb_reg', "default"): 'APB 主端序列器：啟動後依序發出 `N_REG` 筆 APB 存取（位址 / 資料 / 讀寫取自 `i_addr`、`i_data`、`i_wren` 陣列）。啟動條件 `init_en`：上電後倒數 `N_DELAY` 拍自動觸發（`i_init_en` 為 0 時），或 `i_init` 上升沿手動觸發。狀態機 IDLE → SEQ_START（拉 `psel`，下一拍 `penable`，等 `pready`）→ 記下這筆的位址與讀回值（`reg_addr` / `reg_rdbk`）→ SEQ_WAIT 等 `N_DELAY` 拍 → 下一筆；最後一筆完成時回 IDLE 並拉 `o_done`。`o_err` 記錄回應中的 `pserr`。用在 `sys_init` 開機時寫一串初始暫存器。',
    ('moving_avg', "default"): '2^N 點滑動平均（N = `i_cfg_avg_fact`）。每個輸入樣本先加進累加和 `data_sum_r`，同時寫進延遲 FIFO `dly_buffer`。收滿 2^N 個樣本後（`is_cnt`）每來一個新樣本：SUM 狀態讀出 FIFO 最舊的樣本，AVG 狀態把它取負放進 `data_reg`（下一拍從和中扣掉），並輸出 `avg_data = data_sum_r >> N`；SUB 狀態結束這一輪。改變 N 時清空和與 FIFO 重新累積；N = 0 時直接輸出輸入值。',
    ('odd_even_gen', "default"): '只有兩行接線：把輸入的 `sel`（目前是奇數還是偶數行）與 `bypass` 放進延遲管線的第 0 級（`selq[0]`、`bq[0]`），後面的級數在 generate 迴圈裡逐拍往後推，讓這兩個控制訊號與資料的管線延遲對齊。',
    ('packetizer_static', "default"): '固定樣式（static pattern）的 packetizer。`pattern_select` 經 `fixed_pattern_map()` 查表，得到該樣式的參數：需要的列數、每列是否讀取新輸入的 `pattern_ld_arr`、最大列號 `pattern_max_addr`、延遲 `pattern_latency`；樣式不在 `ENABLED_PATTERNS` 或查無此樣式時 `pattern_supported` 為 0。輸入資料在 `adv_pipe`（有資料且未被 stall，或處於 wait）時推進 `NUM_CYCLES` 級的歷史管線 `din_pipe`，`sort_dout` 依樣式從這些歷史拍中挑出位元組重新排列（bypass 時樣式 0 = 不排列）。`din_valid` / `din_tlast` / `pattern_cycle` 各延遲兩拍與排序結果對齊，`vp_ctrl` 標出這一拍要寫到哪個虛擬埠（第 0 個，或 `duplicate` 時全部）。與可程式版的差別：樣式寫死在 RTL，不用 RAM。',
    ('pause_gen', "default"): '產生 Ethernet PAUSE 訊框的控制。`i_start` 上升時（且目前不忙）IDLE → LOAD → CNT_QUANTA：`en_pause` 拉起，由 `pause_to_axis` 送出 PAUSE 封包，並倒數 pause quanta，數完到 DONE。`i_start` 下降沿時進 RESUME_TRAFFIC：再送一次（quanta = 0 的）PAUSE 讓對方立即恢復傳送。另外統計每秒送了幾次 PAUSE：`heartbeat`（每秒一次的脈衝）經三級同步，上升沿時把 `pause_cnt` 存到 `pause_per_sec_cnt` 並歸零；每次離開 IDLE 就加一。',
    ('priority_arb', "default"): '固定優先權仲裁加上鎖定：`out` 是 `req` 的 find-first（最低位優先）。上一拍的授權 `gnt_d1` 若仍在請求，或 `STICKY_EN` 時匯流排不是 idle，就鎖住沿用 `gnt_d1`；不鎖且非 idle 時輸出 0（等目前封包結束）；idle 時才給新的最高優先請求。換句話說：封包進行中不換人，封包之間才重新比優先權。',
    ('ptp_calc', "default"): 'PTP 的 offset 與路徑延遲計算，兩個獨立的狀態機。共同前處理：`dly_asymm` = 設定的非對稱延遲 + IP 內部非對稱；`sync_cf` = Sync 與 Follow_Up 的 correctionField 相加；`dly_cf` 同理。每個時間戳 `{sec, ns}` 都先換算成以奈秒為單位的定點數（`*_TS*_MULTI` 狀態用多拍乘法器，等 `sync_timer_done` / `dly_timer_done`）。Sync 路徑：`i_sync_ld` 時取 t1（master 送出）、t2（本地收到），算 `t1 − t2`，加上 correctionField 得 `ofm_no_dly`，再加非對稱修正，最後加上平均路徑延遲 `mean_dly_avg`，輸出 offset `o_ofm`（給 DPLL 當相位誤差）。Delay 路徑：E2E 模式下 t1/t2 是 Delay_Req 的兩端時間，差值加 CF 成 `dly_sm`，另一半直接用 Sync 路徑的 `ofm_no_dly`；P2P 模式另外取 t3/t4 算 `dly_ms`。兩者相加取絕對值再除以 2 成 `mean_dly`，送 `u_moving_avg` 平滑後回到 offset 計算。',
    ('ptp_dly', "default"): '負責送出量測路徑延遲用的 PTP 訊息，並收集時間戳。觸發：gPTP / 1588 P2P 模式下每個 PPS 送一次 Pdelay_Req（`pdly_req_tx`），E2E 模式則由 `ptp_sync` 的 `i_dly_req`（收到 Sync 之後）觸發 Delay_Req。收到對方的 Pdelay_Req 時記下它的收到時間、序號與來源 port（`pdly_req_rx`），準備回 Pdelay_Resp。狀態機 WAIT_FOR_PDLY_REQ_EN 依情況設定要送的訊息（型別、長度 44 / 54 byte、目的 MAC：P2P 用不轉發的多播位址）→ TX_PDLY_REQ 送出 → WAIT_FOR_TX_PDLY_REQ_STAMP 等 MAC 回報送出時間戳：送 Pdelay_Resp 之後，用這個時間戳再送一個 Pdelay_Resp_Follow_Up（two-step）；送 Pdelay_Req / Delay_Req 時則記下 t1。訊息欄位跨到 host 時脈（`u_ptp_egress_data_cdc`）後組成 `ptp_tx_data`（L2 header + PTP 共用 header + 時間戳 + requestingPortIdentity，clockIdentity 由 MAC 插入 `FFFE` 產生），以 `o_ptp_tx_vld` 通知送出。回應訊息到達時以 `is_src_resp_match`（序號、port、clock ID 都相符）過濾，再輸出 t1–t4 與 correctionField（`o_dly_*`）給 `ptp_calc`。',
    ('ptp_egress', "default"): 'PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0），下游的 `tready` 回接給內部，`o_ptp_egress_busy` 取自封包產生器的 busy。實際組封包的邏輯在 `vec_to_axis` 子模組裡。',
    ('ptp_ingress', "default"): 'PTP 收進路徑：`axis_to_ptp` 把收到的 PTP 封包收成一個寬向量 `ptp_ingress_data`，這裡把它按 byte 拆成陣列 `o_ptp_ingress_data` 給後續解析。`ptp_done` 固定為 1，表示使用端隨時可接收，向量不會卡住。每收到一個 PTP 訊息（`ptp_ingress_vld`）時把該封包的 `tuser`（時間戳相關旗標）鎖存，輸出成 `o_inp_axis_tuser`。',
    ('ptp_sync', "default"): '處理收到的 Sync / Follow_Up 訊息。IDLE 收到 Sync 時記下序號、來源 port / clock ID、本地收到時間 t2（`{i_sec, i_nano_sec}`）與 correctionField。若是 one-step（`flag[9]` two_step 為 0），Sync 本身就帶 t1，立即輸出 `sync_ld` 並發 `dly_req`（觸發送 Delay_Req）。two-step 時進 SYNC 狀態等 Follow_Up：序號、來源 port、clock ID 都與剛才的 Sync 相符才採用它帶的 t1 與 correctionField，然後輸出 `sync_ld` / `dly_req`；等待中又來新的 Sync 就以新的取代。',
    ('ptp_timer', "default"): 'PTP 本地時鐘：`{sec, nano_sec}`，奈秒帶 `W_FRAC_NS` 位小數。每拍加上增量 `inc`（標稱值加 DPLL 的頻率調整 `i_fa_adj`），所以頻率可以微調。提前一拍算好「加兩次增量」的 `nano_sec_2inc_r`，並比較是否超過 10^9（`nano_sec_gt_bil`）：超過時秒數加一、奈秒減 10^9（小數保留），同時輸出一拍 `o_pps`。`i_sync_ts_vld` 時直接把時間設成 `i_sync_ts`（粗同步：秒與奈秒，小數清 0）。`o_dly_asymm_ns` 是累積的非對稱延遲修正取整數奈秒部分。',
    ('ptp_top', "default"): 'PTP 鎖定流程的控制旗標。`pps_det` 是一個 3 位移位暫存器：每個 PPS 移入 1，收到 Sync（`sync_ld`）就清 0——連續 3 個 PPS 都沒收到 Sync（`pps_det[2]`）視為失鎖。`latch_sync` / `latch_dly` 在 DPLL 致能的上升沿或失鎖時拉起，表示「下一個 Sync / Delay 結果要拿來重新粗同步」；用掉後清 0。`first_sync_rx` / `first_dly_rx` 記錄是否收到過 Sync / Delay 結果，`*_dpll_en` 版本表示 DPLL 致能後是否已完成第一次，失鎖或關閉 DPLL 時清除。`first_sync_rx_dpll_en` 輸出成 `o_ptp_en_sync_rx`，這四個旗標也放在狀態暫存器 `ptp_sync_stat` 供軟體查詢。',
    ('pulse_sync', "default"): '單拍脈衝跨時脈（toggle 式）：來源端每收到一個 `i_src_pulse` 就把 `src_pulse_reg` 翻轉一次；這個電位經同步器到目的端成 `dst_pulse_sync`，目的端再與前一拍比較（XOR），每次翻轉就產生一拍 `o_dst_pulse`。兩端都要等 `u_cdc_reset_handshake` 回報 init_done 才開始動作。兩個脈衝間隔小於同步延遲時，兩次翻轉互相抵消。',
    ('reg_cdc', "default"): '多 bit 暫存器值的握手式跨時脈。A 端：`i_a_val` 時把值鎖進 `a_reg_q`；`a_val_qq` 在偵測到新請求（`a_val_q` 上升）時拉起並保持，直到 B 端回來的 ack（`b2a_ack` 經兩級同步）才放開，同時把值固定在 `a_reg_qq`。B 端把 `a_val_qq` 同步三級，看到它時取 `a_reg_qq`（此時已穩定）輸出到 `o_b_reg`，並以 `o_b_val` 通知。值在握手期間不變；握手進行中的新值要等下一次 `i_a_val` 才送出。',
    ('reset_sync', "default"): '非同步 assert、同步 deassert 的 reset 同步器：`i_arst_n` 一拉低，所有級立刻進 reset；放開後 `i_srst | ~i_locked`（軟體 reset 或 PLL 尚未鎖定）經 `aasr_rst` → `aasr_rst_q` 兩級，對齊 `i_clk` 才放開 `o_arst_n`。PLL 失鎖時也會重新進 reset。',
    ('roce_ack', "default"): 'RoCE RC（可靠連線）接收端的 ACK / NAK 產生。每個封包的 header（Ethernet / IP / UDP / BTH）在 `i_hdr_valid` 時鎖存；`pending_*` 記住這個封包的資訊（是不是 STX 資料、是否為訊息的第一 / 最後封包、屬於哪個 sensor 通道），等封包收完（`i_pkt_done`，並帶有是否出錯）再決定回應。決策（依優先順序）：(1) 該通道尚未初始化——採用這個封包的 PSN 作為起點並 ACK；(2) 錯誤注入（測試用）——回 NAK 或 RNR NAK；(3) 啟用 RNR 且下游 STX 通道未就緒——回 RNR NAK（請對方稍後重送）；(4) PSN 等於期望值——接受，期望 PSN 加一、訊息結束時 MSN 加一，若封包要求 ACK（`ack_req`）就回 ACK；(5) PSN 大於期望值（中間掉包）——丟棄並回 NAK（sequence error，同一段只回一次，`has_nacked`）；(6) PSN 小於期望值（重複）——丟棄、不回應。新的 PSN / MSN 寫回每通道的狀態 RAM（`sts_ram_*`），回應封包由 `roce_ack_to_axis` 產生，丟棄判定（`pkt_err`）寫進 `err_fifo` 給資料路徑丟包。',
    ('roce_icrc', "default"): 'RoCEv2 ICRC 計算。進來的封包先經 `axis_mask_data` 把 IP / UDP / BTH 中規定不參與 ICRC 的欄位（TTL、checksum、FECN 等）以 `mask`（由六段 `hdr_mask` 組成）蓋成 1，再進 CRC：每個成交的 beat 由 `eth_crc_inst` 算出「累積到第 j 個 byte」的 `crc_next[j]`，`crc_s` 存整拍之後的值；最後一拍依 `tkeep` 找到最後一個有效 byte，取該位置的 CRC 取反成 `fcs_w`。`tkeep_reduced` 把幾種已知的 RoCE 尾拍長度（WRITE、WRITE IMM、AETH）對應成固定樣式。算好的 ICRC 寫進 `crc_buffer`，資料路徑到封包尾端時（`crc_pkt_done`）彈出，附加到封包後面。',
    ('routing_table', "default"): 'bridge 模式的 MAC 學習與查詢表。學習：每個 sensor 輸入收到封包 header（`hdr_valid` 上升）時取出來源 MAC（`hdr_data[95:48]`）放進 `mac_data`，`mac_valid` 等待 `u_rrarb_sensor` 授權；CAM 空閒時（沒有查詢請求）把「來源 MAC → 這個輸入的 one-hot」寫進 `routing_cam`。查詢：host 端送來 `i_mac_req` 時（查詢優先於學習），用 `u_rrarb_host` 選一個 host 埠，以它的目的 MAC 查 CAM；兩拍後得到結果 `o_dest_port`：廣播 MAC 或 PTP 多播位址送所有埠、全 0 MAC 丟棄、其餘用 CAM 查到的埠。另外偵測 PTP：目的位址是可轉發的 PTP 多播時拉 `o_chk_del_req`，Ethernet type 是 PTP 且訊息型別是 Delay_Req 時拉 `o_is_del_req`，給 bridge 計算駐留時間。',
    ('rrarb', "default"): '分組式輪詢（round-robin）仲裁器。`ptr` 指向上次得到授權者的下一個；請求分成 `N_GROUP` 組、每組 `GROUP_SIZE` 個，以降低大量請求時的邏輯深度。勝出順序：指標所在組裡、指標之後的請求（`ptr_hi`）→ 指標之後的組（`after_group`）→ 指標之前的組（`before_group`）→ 指標所在組裡、指標之前的請求（`ptr_lo`）——效果等同把所有請求攤平後從指標開始找第一個。鎖定規則與 priority_arb 相同：上一拍的授權仍在請求、或 `STICKY_EN` 且不 idle 時沿用 `gnt_d1` / `gnt_idx_d1`；不 idle 又沒鎖時輸出 0。只在 `idle` 時更新指標到這次授權者的下一個，所以每個請求者輪流得到一個完整封包。',
    ('rx_ls_parser', "default"): '低速（控制面）回覆封包共用一條輸出路徑，這裡做三件事。(1) 每個產生回覆的子模組（ECB、BOOTP、事件中斷）各自提供目的 host IP 與 payload 長度，依目前送出的來源 `out_axis_idx` 選一組（`hif_ip_addr`、`hdr_pld_len`）給 `u_axis_hdr` 組 IP / UDP header；ARP / ping 回覆自己帶完整 header，所以這兩項填 0。(2) 組好的封包經 `u_axis_buffer` 緩衝後，依封包附帶的 host 索引 `wout_axis_thost_idx` 只把 `tvalid` 送到那一個 host 埠的 `o_axis_tvalid[i]`，並把該埠的 `tready` 接回——資料匯流排對所有埠共用，以 valid 選埠。',
    ('rx_parser', "default"): '只接狀態暫存器：`stat_reg` 的 `inst_dec_stat` 固定為 0，`ipv4_chksum_err_cnt` 接到 IPv4 checksum 錯誤計數器 `parser_ipv4_chksum_err_cnt` 的低 32 bit，軟體可經 `u_reg_map` 讀到。rx_parser 主要的解析與分流邏輯在另外兩個六角形（欄位抽取・分類・IPv4 checksum，以及讀出控制・分流）。',
    ('s_apb_ram', "default"): 'APB 可存取的 RAM，同時給使用端讀寫。APB 端（`i_aclk`）把 `psel & penable` 轉成一拍的 `reg_wren` / `reg_rden`，並鎖存位址與寫入值；這兩個脈衝經 `u_wr_en_sync` / `u_rd_en_sync` 同步到使用端時脈（`i_pclk`）。使用端時脈下 RAM 只有一個埠，所以 APB 存取優先：同步後的 APB 讀寫那一拍，RAM 位址、資料、致能都改用 APB 的值；這時 `o_rd_data_valid` 為 0，使用端的讀取被擋下，之後再用 `addr_prev` 重讀一次。APB 讀值暫存在 `reg_rdata_q`，經 `u_rdy_sync` 回到 APB 時脈當 `pready`；位址超過 `R_CTRL` 時讀值是 `0xBADADD12`。',
    ('s_apb_reg', "default"): 'APB 控制暫存器本體：在 APB 時脈（`i_aclk`）下，寫入且位址合法（`!reg_addrerr`）時把 `reg_wdata` 寫進 `reg_ctrl[reg_addr]`，同時 `reg_wdval` 拉一拍；reset 值來自參數 `RST_VAL` 的每 32 bit。`reg_ready` 在任何讀寫後一拍回應 APB。控制值再送到 `u_ctrl_cdc` 搬到使用端時脈（`i_pclk`）；同時脈設定下則直接用 `reg_ctrl_q` 打一拍輸出成 `o_ctrl`。',
    ('sc_fifo', "default"): '單時脈 FIFO：`wr_en = wr & ~full` 時寫 `mem[wr_ptr]`、指標前進；`rd_en = rd & ~empty` 時讀出 `dout`，下一拍 `dval`。`count` 是目前筆數；`full` / `empty` / `afull` / `aempty` 都是暫存器輸出，由「下一拍的筆數」加上這拍是否還在讀寫算出，不會有組合路徑。依參數選擇記憶體樣式（LUT / block RAM / 一般）與同步或非同步 reset。`over` / `under` 標出滿時寫、空時讀的錯誤請求。',
    ('spi', "default"): 'SPI 位元組層控制器，支援 single / dual / quad（`spi_width` 0 / 1 / 2）與四種 SPI mode（CPOL / CPHA）。IDLE 收到 `start` 時鎖存這個 byte 的命令（讀 / 寫 / 是否結束、寬度、分頻 `prescaler`），拉低選定目標的 `CS_N`，SCK 停在 CPOL 電位，並先把第一筆資料放上 SDIO。CS_SETUP 固定等兩個 SCK 週期才開始時脈。之後 SEND / WAIT 兩個狀態交替翻轉 SCK（每 `prescaler + 1` 拍一次）：SEND 邊緣上把寫入資料左移、讀取時從 SDIO 取樣進 `rRdData`（每次 1 / 2 / 4 bit）；WAIT 邊緣上送出下一段寫入資料。一個 byte（`rSentCnt` 到 8）結束時：若是結束命令就拉高 CS 回 IDLE；若要求 turnaround（例如讀取前的 dummy cycle），進 TURNAROUND 空轉 `turnaround_len` 個時脈並放開 SDIO；否則立即接著下一個 byte（`cmd_ack` 通知上層），CS 保持低。讀滿一個 byte 時拉 `rd_data_valid`。',
    ('spi_ctrl_fsm', "default"): 'SPI 交易層：把軟體寫在 data buffer 裡的一筆交易（命令長度、寫入長度、讀取長度、turnaround 長度）拆成一連串 byte 命令交給 `spi`。`fsm_start` 時若設定合法就開始（`busy`，同時放在狀態暫存器 bit 0），否則設 `cmd_err`。狀態依序 SPI_CMD（送命令 / 位址 byte）→ SPI_WRITE（寫入資料 byte）→ SPI_TURN（需要時插入 turnaround）→ SPI_READ（讀取 byte）→ SPI_DONE，每個 byte 完成（`cmd_ack` 上升）才前進，`transaction_cnt` 計數已送的 byte，最後一個 byte 拉 `stop` 讓 CS 拉高。讀到的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`），交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 存取。',
    ('streaming_cdc', "default"): '固定速率的跨時脈串流：來源端在目的端就緒（`dst_ready` 經 `u_dst_ready_sync` 同步）且 FIFO 未接近滿時寫入。有 `PHASE_INCREMENT` 設定時用相位累加器控制寫入速率：每拍加上增量，進位時才產生一次 `src_valid`。目的端只要 FIFO 不空就讀（`fifo_rd_en = !fifo_empty`）。',
    ('sys_init', "default"): '開機初始化的觸發與完成旗標：`i_init` 的上升沿產生 `init_en`（一旦拉起就保持），啟動 `u_reg_init`（m_apb_reg）依序寫入初始暫存器表；`u_reg_init` 回報 `init_done` 後，`o_done` 被設起並保持到 reset。',
    ('uart', "default"): 'UART 收發核心。鮑率：`baud_counter` 每 `baud_div + 1` 拍產生一個 `baud_tick`，每個位元佔 `OVERSAMPLE` 個 tick（過取樣）。發送（`tx_en`）：TX_IDLE 線路保持 1；有資料（`tx_valid`）時依 `data_width`（5–8 bit）截取資料、算好同位元（`parity_mode`：無 / 奇 / 偶）與停止位長度，依序送 TX_START（0）→ TX_DATA（LSB 先送）→ TX_PARITY（有啟用才送）→ TX_STOP（1，長度依 `stop_bits_mode`）。接收有自己的鮑率計數器：偵測到起始位的下降沿就把計數器對齊（預設 2，補償兩級同步延遲），之後在每個位元中間取樣（可選 glitch filter：在一個視窗內多數決），檢查同位元與停止位，結果輸出 `rx_data` / `rx_valid` 以及 `rx_parity_error`、`rx_frame_error`、`glitch_error`。`loopback_en` 時 TX 直接接回 RX 供自我測試，`rts_n` / `cts` 提供硬體流量控制。',
    ('uart_ctrl_fsm', "default"): 'UART 的暫存器介面與 FIFO 管理。資料寬度設定 `data_width_sel`（00 / 01 / 10 / 11）轉成實際位元數 8 / 7 / 6 / 5 給核心。資料暫存器（APB 位址 0x40 / 0x44 / 0x48）：寫 0x40 把一個 byte 推進 TX FIFO（讀它可知 TX FIFO 是否滿）；讀 0x44 從 RX FIFO 取出一個 byte（FIFO 空時不取）；讀 0x48 得到最後一次讀出的 RX byte（`last_rx_byte`，不會從 FIFO 取）；其他位址讀到 `0xDEADBEEF`。APB 回應延遲兩拍（`data_pready_reg`）。狀態旗標都是 sticky：TX FIFO 空 / 幾乎滿 / 幾乎空、RX 同位元錯、frame 錯、glitch 錯、TX / RX 溢位，一旦發生就保持，直到軟體寫對應的清除位元（FIFO reset 也會清除 FIFO 相關的旗標）。`rx_fifo_level` 自己追蹤 RX FIFO 筆數（寫加一、讀減一）。',
    ('vec_to_axis', "default"): '把一個固定長度的向量送成 AXI-Stream 封包。`trigger` 上升沿啟動：資料佔 `D_CYCLES` 拍，必要時再補 `P_CYCLES - D_CYCLES` 拍 padding。狀態機 AXI_SEND（送資料，下游 ready 才前進）→ AXI_PAD（補零）→ AXI_PAD_LAST / AXI_LAST（最後一拍拉 `tlast`，`tkeep` 用參數 `TKEEP_VAL`）→ AXI_IDLE。`is_busy` 從觸發那拍到最後一拍被接受為止都是 1。',
    ('vec_to_axis_dyn_len', "default"): "長度可變版本的 vec_to_axis：`trigger` 上升沿時鎖存 `data`、`tuser` 與 `byte_len`，算出要送幾拍（`r_d_cycles`，不足一拍算一拍）與最後一拍的 `tkeep`（`~('1 << byte_len 的餘數)`）。之後每拍送 `r_data` 的第 `cnt` 段，最後一拍拉 `tlast`；長度剛好是整拍倍數時最後一拍 `tkeep` 全 1。`tuser` 整包都帶著觸發時的值，`is_busy` 表示正在送。",
})


# Layout of the APB RAMs (s_apb_ram instances): (module, instance) -> (intro, [(offset, content, bits, note)]).
# Offsets are bytes from the RAM's base; a string offset is a range written out.
RAM_MAPS = {
    ("dp_pkt_top", "u_config_ram"): [
        ("兩種配置", "每個虛擬埠（VP）一段 16 word（`0x40` byte），VP `n` 的位址 = 基底 + `n × 0x40`，最多 32 個 VP（`R_CTRL = 512` word）；"
         "下表都是 VP 0。同一段 16 word 有**兩種配置**，由參數 `BUFFER_4K_REG` 決定"
         "（[dp_pkt_top.sv#L269–L297](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L269-L297)）：\n\n"
         "- **4K 模式**（`BUFFER_4K_REG = 1`，**`HOLOLINK_top` 用的就是這個**，[HOLOLINK_top.sv#L1561](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1561)）："
         "host buffer 是一個等間距的環——第 `n` 個 buffer 的起點 = `PAGE_LSB/MSB` + `n × PAGE_INC`，`n` 從 `MAX_BUFF` 的起始指標數到結束指標再繞回；"
         "指標 12 bit，所以最多 4096（4K）個 buffer。\n"
         "- **非 4K 模式**（`BUFFER_4K_REG = 0`，RTL 的預設值；RTL 註解 L221–L236 寫的是這個配置）：最多 4 個 buffer，各自一個起點位址（word 2–5），"
         "用 `roce_buf_mask` 的 4 個 bit 選哪些啟用，依序輪流。\n\n"
         "位址單位：buffer 起點、間距與狀態 RAM 的 `vaddr` 都以 **page = 128 byte**（`NUM_PAD_BITS = 7`）為單位；"
         "送出的 RETH 位址 = `vaddr << 7`，再接上 `PAGE_MSB[31:1]` 當 VA[63:33]。host 軟體（`data_channel.hpp`）以 4K 模式的配置寫入。", None),
        ("4K 模式（HOLOLINK_top 使用）", "", [
            (0x00, "`DP_QP`", "[23:0]<br/>[24]<br/>[31:25]", "目的 QP（CoE 時 [5:0] 是 channel）<br/>1722B 模式（`sensor_is_1722b`）<br/>`threshold_idx`：line 長度的 log2（byte），決定何時標 line end"),
            (0x04, "`DP_RKEY`", "[31:0]", "RETH 的 R_Key"),
            (0x08, "`DP_PAGE_LSB`", "[31:7]", "buffer 0 起點的 byte 位址 [31:7]（= page 編號的低 25 bit）"),
            (0x0C, "`DP_PAGE_MSB`", "[0]<br/>[31:1]", "起點 page 編號的 bit 25<br/>RETH 位址的 VA[63:33]（固定高位）"),
            (0x10, "`DP_PAGE_INC`", "[25:0]", "相鄰 buffer 的間距（page）；1722B 時不用"),
            (0x14, "`DP_MAX_BUFF`", "[27:16]<br/>[11:0]", "起始 buffer 指標<br/>結束 buffer 指標（到了繞回起始）"),
            (0x18, "`DP_BUFFER_LENGTH`", "[31:0]", "一個 frame 的 byte 數（也用來判斷 frame 最後一包）"),
            (0x1C, "（未用）", "", ""),
            (0x20, "`DP_HOST_MAC_LOW`", "[31:0]", "host MAC [31:0]"),
            (0x24, "`DP_HOST_MAC_HIGH`", "[15:0]", "host MAC [47:32]"),
            (0x28, "`DP_HOST_IP`", "[31:0]", "host IPv4 位址"),
            (0x2C, "`DP_HOST_UDP_PORT`", "[15:0]<br/>[16]", "host UDP 埠<br/>`md_disable`：不送 metadata 封包（單包模式）"),
            (0x30, "（未用）", "", ""),
            (0x34, "`DP_VLAN`", "[16:0]", "直接當 `tuser` 送往 `eth_pkt`：[15:0] VLAN TCI、[16] 插入 VLAN tag"),
            (0x38, "（未用）", "", ""),
            (0x3C, "`PSN`", "[23:0]", "目前 PSN；header FSM 每送一包回寫（host 可讀，寫入會被覆蓋）"),
        ]),
        ("非 4K 模式（BUFFER_4K_REG = 0）", "", [
            (0x00, "`roce_dest_qp`", "[23:0]<br/>[24]<br/>[31:25]", "目的 QP<br/>1722B 模式<br/>`threshold_idx`（line 長度 log2）"),
            (0x04, "`roce_rkey`", "[31:0]", "RETH 的 R_Key"),
            (0x08, "`roce_buf_start[0]`", "[25:0]", "buffer 0 起點（page）"),
            (0x0C, "`roce_buf_start[1]`", "[25:0]", "buffer 1 起點（page）"),
            (0x10, "`roce_buf_start[2]`", "[25:0]", "buffer 2 起點（page）"),
            (0x14, "`roce_buf_start[3]`", "[25:0]", "buffer 3 起點（page）；FSM 依目前 `buf_ptr[1:0]` 只讀其中一個"),
            (0x18, "`roce_buf_len`", "[31:0]", "一個 frame 的 byte 數"),
            (0x1C, "`roce_buf_mask`", "[3:0]", "4 個 buffer 的致能；送完一個 frame 換到下一個致能的 buffer"),
            (0x20, "`host_mac_lo`", "[31:0]", "host MAC [31:0]"),
            (0x24, "`host_mac_hi`", "[15:0]", "host MAC [47:32]"),
            (0x28, "`host_ip_addr`", "[31:0]", "host IPv4 位址"),
            (0x2C, "`host_udp_port`", "[15:0]<br/>[16]", "host UDP 埠<br/>`md_disable`"),
            (0x30, "`roce_buf_fixed_msb`", "[31:1]", "RETH 位址的 VA[63:33]"),
            (0x34, "VLAN", "[15:4]<br/>[3]<br/>[2:0]", "VLAN ID<br/>插入 VLAN<br/>PCP（重排成 `tuser = {[3], [2:0], 0, [15:4]}`）"),
            (0x38, "（保留）", "", ""),
            (0x3C, "`PSN`", "[23:0]", "目前 PSN（FSM 回寫）"),
        ]),
        ("FSM 讀取順序", "header FSM 從 `cfg_ram_addr[3:0]` = 0 開始逐拍加一，經上面的對照轉成實際的 word。RAM 讀出晚一拍，所以第 k 步收到的是第 k−1 步位址的資料。"
         "一個 frame 的第一包讀完全部，中間封包只讀前 7 步（buffer 與長度相關的設定），MAC / IP / UDP / VLAN 改用 Eth RAM 的快取。", [
            ("步 0→1", "`DP_BUFFER_LENGTH`（0x18）", "4K／非 4K 相同", "→ `roce_buf_len`"),
            ("步 1→2", "4K：`DP_PAGE_INC`（0x10）<br/>非 4K：`roce_dest_qp`（0x00）", "", "→ `roce_buf_inc`<br/>→ `roce_dest_qp`・1722B・threshold"),
            ("步 2→3", "4K：`DP_PAGE_LSB`（0x08）<br/>非 4K：`fixed_msb`（0x30）", "", "→ `roce_buf_start[24:0]`<br/>→ `roce_buf_fixed_msb`"),
            ("步 3→4", "4K：`DP_PAGE_MSB`（0x0C）<br/>非 4K：`buf_start[buf_ptr]`（0x08–0x14）", "", "→ `roce_buf_start[25]`・`fixed_msb`<br/>→ `roce_buf_start`"),
            ("步 4→5", "4K：`DP_QP`（0x00）<br/>非 4K：`roce_rkey`（0x04）", "", "→ QP・1722B・threshold<br/>→ `rkey`"),
            ("步 5→6", "4K：`DP_RKEY`（0x04）<br/>非 4K：`roce_buf_mask`（0x1C）", "", "→ `rkey`<br/>→ `roce_buf_mask`"),
            ("步 6→7", "4K：`DP_MAX_BUFF`（0x14）<br/>非 4K：`host_mac_lo`（0x20）", "", "→ 起始 / 結束指標<br/>→ MAC [31:0]"),
            ("步 7–B", "其餘：IP、UDP、MAC、VLAN", "", "只在 frame 第一包讀"),
        ]),
    ],
    ("ctrl_bus_evt_fsm", "u_config_ram"): (
        "前 32 word 是每個事件的程式起點，其餘放程式本體（`R_CTRL = 1024` word）。"
        "程式格式與各指令的行為見 [`ctrl_bus_evt_int`](@/rx_ls_parser/ctrl_bus_evt_int.md) 的序列器說明。",
        [
            (0x000, "事件 0 的程式起點", "[31:0]", "程式第一個 word 的 byte 位址（FSM 用 `>> 2` 當 word index）"),
            (0x004, "事件 1 的程式起點", "[31:0]", "同上"),
            ("…", "…", "", ""),
            (0x07C, "事件 31 的程式起點", "[31:0]", "同上"),
            ("0x080–0xFFC", "程式本體", "", "自由配置，從起點開始依序排列"),
            ("程式：第 1 word", "cmd word", "[2k+1:2k]", "第 k 條指令的 opcode：`00` POLL、`01` WRITE、`10` READ、`11` NOP（實際行為同讀取比對）；16 條用完再讀下一個 cmd word"),
            ("程式：每條指令", "APB 位址", "[31:0]", "`0xFFFF_FFFF` 表示程式結束"),
            ("", "資料", "[31:0]", "WRITE 的寫入值；POLL 的比對值；READ 時這格被寫回讀到的值"),
            ("", "遮罩（只有 POLL）", "[31:0]", "POLL 重複讀，直到 `讀值 & 遮罩 == 比對值`"),
        ]),
    ("roce_ack", "u_host_qp_ram"): (
        "固定只有 2 word（`R_CTRL = 2`），以 SIF TX 編號的最低位讀取，所以 SIF TX 2、3 會讀到 0、1 的內容（）。"
        "只有 host 埠 0 的 RAM 回應 APB 讀取。",
        [
            (0x0, "SIF TX 0（以及 2）", "[23:0]<br/>[28:24]", "host 端 QP（ACK / NAK 的目的 QP）<br/>RNR NAK 的 RNR timer"),
            (0x4, "SIF TX 1（以及 3）", "[23:0]<br/>[28:24]", "同上"),
        ]),
}


# Field tables for logic blocks that are memories or have a fixed layout: (module, id) -> [(title, rows)];
# the first row of each table is its header. Shown on the logic page and as its figure.
LOGIC_TABLES = {
    ("dp_pkt_top", "sts"): [("狀態 RAM 每筆欄位（89 bit）", [
        ["*位元", "名稱", "讀出時的意義", "STORE 寫回的值"],
        ["[0]", "已執行過", "0 = 這個 VP 第一次執行（is_first_run）", "1"],
        ["[1]", "is_last", "下一包是 frame 的最後一包", "nxt_pkt_is_last"],
        ["[2]", "pkt_is_done", "上一個 frame 已送完", "(is_last && 非 imm) || 單包模式"],
        ["[3]", "!is_new", "0 = 下一包是新 frame 的開始", "!pkt_is_imm（送完 metadata 後歸 0）"],
        ["[15:4]", "buf_ptr", "目前使用的 host buffer 編號", "imm 封包時換成 buf_ptr_nxt"],
        ["[16]", "line_end", "下一包結束在一個 line 的邊界", "nxt_pkt_le"],
        ["[40:17]", "psn", "下一包的 PSN", "psn + 1（1722B 的 imm 封包歸 0）"],
        ["[72:41]", "vaddr", "下一包的寫入位置（page = 128 B）", "roce_nxt_vaddr（本包位置 + 長度，進位到 page）"],
        ["[88:73]", "frame_num", "frame 編號", "imm 封包時加一"],
    ])],
    ("dp_pkt_top", "crcram"): [("CRC RAM 每筆欄位與存取時機", [
        ["*項目", "內容"],
        ["欄位", "[31:0] 這個 VP 目前 frame 的 CRC 中間值"],
        ["讀", "header FSM 不在 IDLE 時，位址 = crc_idx（啟動中的 VP）"],
        ["使用", "新 frame：起始值全 1；否則用讀出值接續計算"],
        ["寫", "dp_pkt 送完一包（crc_valid）時寫回 crc_out"],
        ["frame 結束", "讀出值 XOR dp_pkt_crc_xor → frame_crc，放進 metadata"],
    ])],
    ("dp_pkt_top", "ethram"): [("Eth RAM 每筆欄位", [
        ["*位元", "名稱", "來源（frame 第一包）"],
        ["[47:0]", "目的 MAC", "設定 RAM DP_HOST_MAC_LOW / HIGH"],
        ["[79:48]", "目的 IP", "設定 RAM DP_HOST_IP"],
        ["[95:80]", "目的 UDP 埠", "設定 RAM DP_HOST_UDP_PORT[15:0]"],
        ["[111:96]", "IPv4 header checksum", "7 級加法樹算出（單包模式的 imm 封包保留舊值）"],
        ["[112+W_USER-1:112]", "tuser（VLAN）", "設定 RAM DP_VLAN"],
    ]), ("存取時機", [
        ["*動作", "時機"],
        ["寫", "CALC 狀態且 fsm_cnt = 17（只有讀完整段設定的 frame 第一包會到這裡）"],
        ["讀", "FSM 不在 IDLE 時持續讀，位址 = 這次選中的 VP"],
    ])],
}


# More on each detail page, shown under its figure: (module, slug) -> markdown.
_U = "https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/"
DETAIL_MORE = {
    ("dp_pkt_top", "fsm"): f"""## 各狀態做什麼

`roce_state`（[dp_pkt_top.sv#L776–L915]({_U}dp_pkt/dp_pkt_top.sv#L776-L915)）。`fsm_cnt` 是讀設定 RAM 的步數，也是 CALC 內的時間軸。

| 狀態 | 做什麼 | 往下一個狀態 |
|---|---|---|
| IDLE | `axis_sif_arb`（rrarb）有選出的 VP（`sif_req`）時，記下 VP 編號 `sif_gnt_idx` 與 host 埠 `hif_gnt_idx`，送出狀態 RAM 讀取。同時累積各 VP 提早結束的 frame（`sif_eof`）。 | 有請求 → LOAD_STS |
| LOAD_STS | 等設定 RAM 第一筆讀出。決定這次送什麼：這個 VP 已有 frame 結束待處理（`sif_eof`）就送 **metadata**（`pkt_is_imm`，RDMA WRITE with Immediate），否則送資料；`pkt_len` = 暫存器 `dp_pkt_len`（page）換算成拍數。上一包的 CRC 已算好且 host 埠不忙時寫回 CRC RAM。 | 讀到資料 → GRANT |
| GRANT | `hdr_type = {{imm, 1722B}}`；決定這次要讀多少步（`fsm_cnt_max`：新 frame、最後一包或 metadata 讀 18 步，否則 7 步）與 commit 點（`fsm_cnt_target`，見下）；`dma_len` = metadata 128 byte，否則封包長度。 | → CALC |
| CALC | 每讀到一筆設定 `fsm_cnt` 加一，並跑位址計算管線（buffer 起點 + `PAGE_INC × buf_ptr`、`vaddr`、下一包位址、line end）。`fsm_cnt` = 15 把新的 PSN 寫回設定 RAM 的 `0x3C`；= 17 寫 Eth RAM。到 commit 點且條件成立時 **commit**：啟動 `dp_pkt` 搬 payload（`pkt_len_en`）與 `dp_pkt_hdr` 產生 header（`hdr_trigger`）。 | `fsm_cnt` 到 max 且已 commit → STORE |
| STORE | `fsm_cnt` ≥ 9 時把下一個狀態寫回狀態 RAM，更新 `sif_eof`（送完 metadata 清掉；資料包是 frame 最後一包時設起，下一輪就送 metadata）。 | → HDR_WAIT |
| HDR_WAIT | 等唯一的 header 產生器（`hdr_formation`）空下來。 | 不忙 → IDLE |

## commit 點（`fsm_cnt_target`）

| 情況 | commit 點 | 意義 |
|---|---|---|
| 這個 VP 第一次執行 | 18 | 所有設定讀完才送 |
| 單包模式（`md_disable`）且連續同一個 VP | 2 | 幾乎立刻送，背對背 |
| 新 frame、最後一包、metadata | 18 | header 要用到完整設定（MAC / IP / checksum） |
| 其他（frame 中間的資料包） | `DUMP_CLK_CYCLES`（4K 模式 7、非 4K 5） | 只需要位址相關的設定，其餘用 Eth RAM 快取 |

到 commit 點時若 host 埠還在送上一包（`pkt_len_en_stall`），或 VP 的資料還沒到（`commit_wait`），`fsm_cnt` 停住等（`fsm_cnt_hold`）；條件成立的那拍才真正 commit：
`pkt_commit = commit_pending && host 埠不忙 && 沒有 preempt && (metadata || VP 有資料)`（[L960–L961]({_U}dp_pkt/dp_pkt_top.sv#L960-L961)）。
因為 commit 可以等到上一包快送完才發生，header 的計算和上一包的傳送是重疊的。

## preempt（紅色路徑）

在 LOAD_STS / GRANT / CALC 處理**資料包**時，若同一個 host 埠上另一個 VP 的 frame 已經結束（`sif_eof` / `sif_wtlast`），或到 commit 點發現這個 VP 已沒有資料（`pkt_no_data_abort`），且 `hif_preempt` 允許，就放棄這次計算直接回 IDLE（[L952–L958]({_U}dp_pkt/dp_pkt_top.sv#L952-L958)）。
被放棄的 VP 狀態沒有寫回，下次輪到時重新計算。
""",
    ("dp_pkt_top", "header"): f"""## RoCE header（70 byte，`hdr_roce`）

[dp_pkt_top.sv#L1155–L1170]({_U}dp_pkt/dp_pkt_top.sv#L1155-L1170)。依 byte 順序：

| 層 | 欄位 | 值 |
|---|---|---|
| Ethernet（14） | 目的 MAC / 來源 MAC / EtherType | host MAC（Eth RAM）／裝置 MAC／`0x0800` |
| IPv4（20） | version・IHL・DSCP・ECN | 4・5・0・0 |
| | total length | `dma_len + 60`（WRITE with IMM 時 `+ 64`） |
| | ID・flags・offset・TTL・protocol | 0・DF（`2`）・0・64・UDP（17） |
| | header checksum | Eth RAM 的快取值（見下） |
| | 來源 / 目的 IP | 裝置 IP／host IP |
| UDP（8） | 來源埠 / 目的埠 | 暫存器 `dp_pkt_dev_udp_port`／設定 RAM 的 host UDP 埠 |
| | length・checksum | `dma_len + 40`（IMM `+ 44`）・0（不使用） |
| BTH（12） | opcode | `0x2A` RDMA WRITE Only；metadata 或單包模式的最後一包用 `0x2B` WRITE Only with Immediate |
| | flags・P_Key・dest QP・PSN | 0・`0xFFFF`・設定 RAM 的 QP・狀態 RAM 的 PSN |
| RETH（16） | VA | `vaddr << 7`（page → byte），VA[63:33] 取設定 RAM 的 `PAGE_MSB[31:1]` |
| | R_Key・DMA length | 設定 RAM 的 R_Key・`dma_len`（metadata 固定 128） |

**ImmDt（4 byte）**：4K 模式 `{{PSN[19:0], buf_ptr[11:0]}}`，非 4K 模式 `{{PSN[23:0], 6'h0, buf_ptr[1:0]}}`（[L1309]({_U}dp_pkt/dp_pkt_top.sv#L1309)）——host 由此知道哪個 buffer 已經填滿。

**metadata 內容**（`wr_imm_data`，[L1310]({_U}dp_pkt/dp_pkt_top.sv#L1310)）：旗標（bit 0 `unsync`：frame 與封包邊界沒對齊、補了 padding；bit 1 `bpw_only`）、PSN、`frame_crc`（整個 frame 的 CRC XOR `dp_pkt_crc_xor`）、frame 開始的 PTP 時間（`sof_ptp`）、這個 frame 的 buffer 位址、`frame_num`、目前 PTP 時間。

**IPv4 checksum 只算一次**：checksum 用 5 級加法樹算（[L1172–L1188]({_U}dp_pkt/dp_pkt_top.sv#L1172-L1188)），把來源 / 目的 IP 和 payload 長度與固定欄位的和（常數 `0xC52D`）加總。它只在讀完整段設定的封包（frame 第一包、最後一包、metadata）時算，存進 Eth RAM；frame 中間的資料包直接沿用。這成立的前提是資料包長度固定——`dp_pkt` 每包一律送 `dp_pkt_len` 拍，資料不足時補 0。

## CoE header（46 byte，`hdr_coe`，1722B 模式）

[L1256–L1269]({_U}dp_pkt/dp_pkt_top.sv#L1256-L1269)。不經 IP / UDP，直接是 Ethernet 封包：

| 欄位 | 值 |
|---|---|
| 目的 / 來源 MAC | host MAC／裝置 MAC |
| EtherType・subtype・sv | `0x22F0`・`0x82`・1 |
| stream ID | 固定 `0x0000_0000_AAAA_AAAA` |
| ACF 訊息型別・感測器 ID | `0x0C`・VP 編號 |
| 時間戳 | 目前 PTP 時間 64 bit |
| sequence number・channel | PSN[7:0]・設定 RAM QP[5:0] |
| flags[3:0] | 1 = frame 開始（新 frame）、2 = frame 結束（metadata / 單包最後一包） |
| flags[7:4] | 1 = 這包結束在 line 邊界 |
| frame 編號・byte offset | `frame_num[1:0]`・位址[27:0] |

RTL 中 VLAN 與 line type 欄位被註解掉，VLAN 改由 `eth_pkt` 依 `tuser` 插入。
""",
    ("packetizer", "prog"): f"""## 控制暫存器 `pack_ctrl`（0x0100_000C）

[packetizer_top.sv#L128–L138]({_U}packetizer/packetizer_top.sv#L128-L138)：

| 位元 | 欄位 | 意義 |
|---|---|---|
| [15:0] | `ld_arr` | 每一列是否讀入新的輸入拍（bit k = 第 k 列） |
| [16] | `pad_enable` | frame 結尾補齊 |
| [17] | `duplicate` | 每一拍同時寫到所有 VP |
| [23:20] | `max_addr` | 排程的最後一列（0–15），到了繞回 0 |
| [27:24] | `latency` | 開始輸出前先累積幾拍歷史 |
| [28] | 致能 | 0 = bypass（資料原樣通過） |

## 設定 RAM 的寫法

`pack_ram_addr`（0x04）[15:4] 選 RAM、[3:0] 選列；寫 `pack_ram_data`（0x08）一次寫入一個 RAM 的一列 32 bit。三組 RAM 依序排成 CLEAR、SORT、VP，每個 32 bit × 16 列。
順序：先寫 `pack_ctrl`，再逐列寫 RAM——每次寫 RAM 都會重新載入 `ld_arr` 的移位暫存器，所以串流進行中改 RAM 會打亂排程。

## 每一列發生什麼

1. 排程 FSM 在列 `r`：若 `ld_arr[r]` = 1，讀進一拍新的輸入，歷史管線往前推一格；否則這一列不讀（輸入端 stall）。
2. SORT RAM 第 `r` 列：每個歷史拍內的位元怎麼重新排列（例如 RAW10 解包）。
3. CLEAR RAM 第 `r` 列（延遲 `PACK_PIPE_COUNT` 拍對齊）：每個輸出單位要從哪一個歷史拍取。
4. VP RAM 第 `r` 列：這一拍的結果屬於哪個 VP（`select`），是否 commit 寫入。
5. 列號加一，到 `max_addr` 繞回 0。一個 line 結束時，若 `latency` ≠ 0 進 WAIT2，不讀輸入、把歷史排空。
""",
    ("eth_pkt", "vlan"): f"""## 插入的位置與內容

Ethernet 封包的 byte 0–5 是目的 MAC、6–11 是來源 MAC；VLAN tag 插在 byte 12，內容是 `81 00`（TPID）加上 2 byte TCI（PCP[15:13]・DEI[12]・VLAN ID[11:0]）。原本 byte 12 起的 EtherType 與後面所有資料往後移 4 byte。

要不要插、TCI 是什麼，由每個來源送進 `eth_pkt` 的 `tuser` 決定（`{{插入, TCI}}`）。Data Plane（`dp_pkt_top`）的 `tuser` 取自設定 RAM 的 `DP_VLAN`：4K 模式下 [15:0] TCI、[16] 插入。

## 逐拍行為（`axis_insert`，`BIT_OFFSET` = 96）

- 封包第一拍：鎖住 `tuser[16]`（這個封包要不要插）。不插就整包原樣通過。
- 64 bit 介面：byte 12 落在第 2 拍（byte 8–15），這一拍輸出 `原 byte 8–11 + 81 00 TCI`，之後每拍都是「上一拍高 4 byte + 本拍低 4 byte」。
- 512 bit 介面：插入點在第一拍內，第一拍就是「原 0–11 + tag + 原 12–59」，之後每拍接上一拍溢出的 4 byte。
- 最後一拍：原資料的有效 byte 數加 4 若超過一拍寬度，多送一拍（`tkeep` 只有溢出的那幾個 byte）。
""",
    ("axis_reg", "skid"): """## 逐拍：下游突然不 ready 時

| 拍 | 上游送 | 下游 ready | `r`（輸出） | `sr`（skid） | 對上游的 ready |
|---|---|---|---|---|---|
| 0 | A | 1 | A | — | 1 |
| 1 | B | **0** | A（沒被取走，保持） | **B（接住）** | 1 → 下一拍變 0 |
| 2 | C（上游看到 ready = 0，保持 C） | 0 | A | B | 0 |
| 3 | C | 1 | **B**（從 skid 補） | — | 1 |
| 4 | D | 1 | C | — | 1 |

第 1 拍下游 ready 為 0 時，上游在同一拍送出的 B 存進 `sr`；對上游的 ready 在下一拍變 0。

`SKID = 0`：只有 `r` 一格，`o_axis_rx_tready = !r_valid || 下游 ready`，ready 是組合路徑，時序較差但少一組暫存器。
""",
    ("rrarb", "grant"): """## 舉例（4 個請求者，round-robin）

| 拍 | req | 上一拍 gnt | idle | 這拍 gnt | 原因 | ptr 之後 |
|---|---|---|---|---|---|---|
| 0 | 0110 | 0000 | 1 | 0010（1） | 從 ptr = 0 開始找，第一個是 1 | 2 |
| 1 | 0110 | 0010 | 0 | 0010 | 持有者 1 還在請求 → 鎖住 | 2 |
| 2 | 0100 | 0010 | 0 | 0000 | 持有者放手，但不是 idle → 先不給 | 2 |
| 3 | 0101 | 0000 | 1 | 0100（2） | idle，從 ptr = 2 找 | 3 |
| 4 | 0001 | 0100 | 1 | 0001（0） | 2 放手且 idle，從 3 找，繞回 0 | 1 |

`idle` 通常接「目前沒有封包在傳」（`axis_arb` 的 `!pkt_active`），所以授權以封包為單位輪流。`STICKY_EN` 時 idle 為 0 就一直鎖住。請求數多時分組搜尋（每組 `GROUP_SIZE` 個）以縮短組合路徑，結果與攤平搜尋相同。
""",
    ("priority_arb", "grant"): """## 與 rrarb 的差別

鎖定規則相同（持有者還在請求就不換；不 idle 就不給新的）。差別只在挑新的那一刻：priority_arb 一律挑 **index 最小** 的請求，沒有指標。
HSB 中的使用處：`dp_pkt_ts` 的時間戳寫入、`ctrl_bus_evt_fsm` 的事件服務順序（事件 0 最優先）、`eth_pkt` 的輸出仲裁（`axis_arb` `ARB_TYPE = "PRIORITY"`）。
""",
    ("axis_arb", "arb"): """## 資料路徑

1. 每一路輸入可選一級 `axis_reg`（`REG[i]`），切斷時序。
2. 仲裁器（`ARB_TYPE` 選 rrarb 或 priority_arb）的 `req` = 各路 `tvalid`，`idle` = `!pkt_active`：`pkt_active` 在授權的那一路送第一拍時設起，看到它的 `tlast` 清掉，所以封包中途不換人。
3. 授權的那一路經多工器接到輸出 `axis_reg`，同時把它的 index 放在 `o_axis_idx`，下游可據此知道封包來源（例如 `rx_ls_parser` 依此選 host IP）。
4. 只有被授權那一路的 `tready` 會拉起，其他路被反壓。
""",
    ("axis_buffer", "path"): """## 寬度轉換與 FIFO

輸入 → `u_axis_in_gearbox`（`IN_WIDTH` → `CENTER_WIDTH`，放寬）→ FIFO（同時脈或跨時脈，深度 `BUF_DEPTH`）→ `u_axis_out_gearbox`（`CENTER_WIDTH` → `OUT_WIDTH`，縮窄）→ 輸出。中間存 `{tlast, tuser, tkcnt, tdata}`，`tkeep` 壓成「最後有效 byte 的索引」以省寬度。

## WAIT2SEND

- 寫入端每寫完一包（含 `tlast` 的那拍）封包計數加一，以 Gray code 經 `u_pkt_cnt_sync` 跨到讀出端。
- 讀出端比較「已寫入封包數」與「已讀出封包數」，不同才表示 FIFO 裡有完整封包可讀（`packet_available`）。
- 所以輸出一定是整包連續送出，不會在封包中間因為 FIFO 空而斷流——下游（例如 MAC）若不能容忍封包內空拍，就要開 `WAIT2SEND`。

## 固定延遲（`LATENCY_CNT`）

讀出端在 FIFO 空或剛送完一包時進入等待，計數到 `LATENCY_CNT` 拍才讀；之後的封包用 `latency_buffer` 記下的偏移接續，使封包之間維持固定間隔。
""",
    ("virtual_port", "flow"): """## 寫入端（packetizer 時脈）

`HOLOLINK_top` 使用 `DYNAMIC_VP = 0`：packetizer 每拍輸出一個寬向量和 `ctrl = {select, commit}`；`commit && din_valid` 時取 `din[select × VP_SIZE +: VP_SIZE]` 這一段寫進跨時脈 FIFO。FIFO 不對寫入端背壓（`NO_BACKPRESSURE`），上游要看 `almost_full`（約 7/8）停止讀取。

## 讀出端（host 時脈）的閘控

`tvalid` 只有在下列任一條件成立時才放行：

| 條件 | 意義 |
|---|---|
| FIFO 不是 almost empty | 至少有約一包的資料，取一包不會中途斷流 |
| 下游已經在取（ready） | 封包進行中，繼續送 |
| FIFO 裡已有 frame 結尾（`tlast_buffered`） | frame 最後一包不滿一包時也放行 |

`dp_pkt` 在一個封包期間不看 `tvalid`，每拍都把資料當成有效。
""",
    ("axis_remove", "vlan"): """## 判斷與移除

- `rx_parser` 從 header 判斷 byte 12–13 是否為 `0x8100`（`is_vlan`，[rx_parser.sv#L246](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L246)）；`axis_remove` 的致能是 `buf_is_vlan && !buf_is_btx`——bridge 轉送的封包（btx）保留 VLAN 原樣轉出，其餘移除 byte 12–15。`o_removed_data` 在 `rx_parser` 沒有接，VLAN TCI 由 `rx_parser` 另外從 header 取出（`r_vlan_tci`）。
- 移除後 byte 16 起的資料往前移 4 byte：第一拍（64 bit 介面是第 2 拍）輸出「移除點之前 + 移除點之後」，之後每拍都是「本拍低位 + 上拍高位」。
- 原封包最後一拍的有效 byte 數若 ≤ 4，這些 byte 已併入前一拍，輸出少一拍；`tkeep` 跟著重算。
- 不是 VLAN 封包時整包原樣通過，`o_removed_data` 為 0。
""",
}


# How a module works, for modules whose own page had little or nothing (shown under 運作).
MODULE_MORE = {
    "axis_drop": "去掉每個封包**開頭**的 `DROP_WIDTH` bit，後面的資料往前補齊（與 `axis_drop_tail` 去尾端相對）。\n\n"
                 "- 狀態機：封包第一拍起進 `STATE_DROP`，被丟的拍不輸出；丟完後進 `STATE_SEND`，每拍輸出「本拍低 `VAL_BITS` + 上一拍剩下的高位」；"
                 "`DROP_WIDTH` 剛好是整拍時走 `STATE_SEND_EVEN` 直接搬。\n"
                 "- 最後一拍：原資料往前移之後若還有剩（`tkeep_final` 上半不為 0），多送一拍 `STATE_SEND_PAD`；`tkeep` 依移動的 byte 數重算。\n"
                 "- 只有封包長於 `DROP_WIDTH` 時才有輸出；只有一拍的封包整包丟掉。\n\n"
                 "| 使用處 | `DROP_WIDTH` | 用途 |\n|---|---|---|\n"
                 "| `ptp_ingress` | 14 × 8 | 去掉 Ethernet header（14 byte），留下 PTP 訊息本體給 `axis_to_ptp` 解析 |\n"
                 "| `roce_icrc` | 6 × 8 | 去掉目的 MAC（6 byte），剩下的來源 MAC + EtherType 正好 8 byte，接著被 `axis_mask` 蓋成全 1 |",
    "axis_gearbox": "AXI-Stream 寬度轉換。\n\n"
                    "| 情況 | 做法 |\n|---|---|\n"
                    "| 輸入 = 輸出寬度 | 直接接線 |\n"
                    "| 放寬且為整數倍（例如 64 → 512） | 依序把 `DOUT/DIN` 拍輸入填進一拍輸出（`cnt_r` 指位置），填滿或遇到 `tlast` 就送出；未填的 byte `tkeep` 為 0 |\n"
                    "| 縮窄且為整數倍（例如 512 → 64） | 一拍輸入拆成多拍輸出，依 `tkeep` 送到最後一個有效 byte 為止 |\n"
                    "| 非整數倍 | 用 `DIN + DOUT` 寬的暫存區累積 byte，夠一拍輸出就送；`tlast` 時把剩餘的一次清出（flush） |\n\n"
                    "`tuser`：整數倍時直接帶過；`USER_LAST_BEAT_MASK` 標出只在封包最後一拍有效的 `tuser` 位元。"
                    "用在 `axis_buffer` 與 `axis_buffer_tx` 的兩端（進 FIFO 前放寬、出 FIFO 後縮回）。",
    "dc_fifo_stub": "`dc_fifo_generic` 的包裝：把埠名改成 `wren` / `wrdin` / `rden` / `rddout` 等，並把非同步 reset `rst` 固定為 0（只用兩端各自的同步 reset）。"
                    "模擬時加上溢位 / 讀空的 assertion。被 `axis_buffer`、`axis_buffer_tx`、`streaming_cdc` 用作跨時脈 FIFO；"
                    "指標與旗標的運作見 [`dc_fifo_generic`](@/lib/dc_fifo_generic.md)。",
    "edge_to_pulse": "把輸入電位的邊緣轉成脈衝。每個 bit 打一拍後與本拍比較：`EDGE_TYPE` = `RISING` 偵測上升、`FALLING` 偵測下降、其他值兩者都偵測。"
                     "偵測到的那一拍立即輸出（組合路徑），`PULSE_WIDTH` > 1 時再由計數器延長到共 `PULSE_WIDTH` 拍。"
                     "用在 `uart_ctrl_fsm`，把 APB 寫入的控制位元變成單拍觸發。",
    "reg_fifo": "用暫存器串成的小 FIFO（預設深度 2），不用 RAM。資料從 `reg_fifo[0]`（= `din`）往 `reg_fifo[DEPTH]` 推進，"
                "每一級在「它後面還有空位」時才前進（`reg_en[i] = !(&reg_valid[DEPTH+1:i])`），讀取時最後一級空出來，整串往前移。"
                "輸出 `dout` 永遠是最後一級，`dval` 表示它有效（first-word fall-through）。"
                "`full` / `empty` 是組合輸出；`over` / `under` 標出滿時寫、空時讀。用在 `dp_pkt_ts`（時間戳）與 `ctrl_bus_evt_fsm`（事件向量）。",
    "ptp_parser": "解析一個 PTP 訊息（`axis_to_ptp` 收成的 byte 陣列，已去掉 Ethernet header）。固定位置取出共用 header 欄位："
                  "byte 0 訊息型別（[3:0]）與 majorSdoId（[7:4]）、byte 1 版本、byte 4 domain、byte 6–7 flags、byte 8–13 correctionField 的奈秒部分、"
                  "byte 20–27 來源 clock ID、byte 28–29 來源 port、byte 30–31 序號，以及之後的時間戳與 requestingPortIdentity。\n\n"
                  "只有同時符合下列條件的訊息才算數：PTP 版本 2、profile 對（gPTP 時 majorSdoId = 1，否則 0）、domain 等於設定值、**封包沒有 VLAN**（`tuser[16]` = 0）。"
                  "接著依訊息型別拉對應的 `o_*_msg_vld`：Sync（0）、Follow_Up（8）、Delay_Resp（9）、Pdelay_Req（2）、Pdelay_Resp（3）、Pdelay_Resp_Follow_Up（A）。",
    "prbs_lfsr_hc": "PRBS31 產生器的一步（純組合邏輯）：多項式 x³¹ + x²⁸ + 1，輸入目前的 31 bit 狀態 `state_in`，一次前進 `DATA_WIDTH`（8 或 16）bit，"
                    "輸出下一個狀態 `state_out`；`data_in` 會一起 XOR 進去（測試資料產生時為 0）。`data_gen` 每送一拍用它前進，輸出取狀態的反相當測試資料。",
    "lfsr_hc": "32 bit CRC 的平行計算（純組合邏輯）：輸入目前的 32 bit 狀態 `state_in` 與一拍資料 `data_in`（寬度 `DATA_WIDTH`），"
               "輸出處理完這一拍之後的狀態 `state_out`，整拍展開成 XOR 樹，一拍算完。"
               "`dp_pkt` 的 `frame_crc_inst` 以整個資料寬度（`W_DATA`）用它，每個資料 beat 前進一次，累積整個 frame 的 CRC（起始值與跨封包接力見 dp_pkt_top 的 CRC RAM）。",
}


# What a reader should come away with from each detail page: (module, slug) -> [points]. Shown as 重點,
# right under 概要, before the figure.
DETAIL_POINTS = {
    ("dp_pkt_top", "fsm"): [
        "一個 `roce_state` FSM 處理所有 VP 與 host 埠，一次處理一個封包的 header；每個 VP 的進度存在狀態 RAM。",
        "FSM 在 CALC 逐步讀設定 RAM 並算位址，到 commit 點（`fsm_cnt_target`）才啟動 `dp_pkt` 與 `dp_pkt_hdr`；host 埠忙或 VP 沒有資料時 `fsm_cnt` 停在 commit 點。",
        "frame 中間的資料包讀 7 步（commit 點 `DUMP_CLK_CYCLES`），MAC / IP / checksum 取自 Eth RAM；frame 第一包、最後一包與 metadata 讀 18 步。",
        "`fsm_preempt` 成立時 FSM 放棄目前資料包的計算回到 IDLE，狀態 RAM 不寫回。",
        "每個 frame 由資料包與一個 metadata 包組成；metadata 用 RDMA WRITE with Immediate（opcode `0x2B`）。",
    ],
    ("dp_pkt_top", "header"): [
        "`hdr_type` 選擇 RoCEv2 RDMA WRITE header（70 byte）或 CoE header（46 byte，EtherType `0x22F0`）。",
        "RETH 位址 = 狀態 RAM 的 `vaddr << 7`，VA[63:33] 取自設定 RAM 的 `PAGE_MSB`。",
        "IPv4 checksum 在 frame 第一包、最後一包與 metadata 時計算並存入 Eth RAM，frame 中間的資料包使用存下的值；資料包長度固定為 `dp_pkt_len`。",
        "metadata 內容：旗標、PSN、frame CRC、frame 開始的 PTP 時間、buffer 位址、frame 編號、目前 PTP 時間。",
    ],
    ("packetizer", "prog"): [
        "排程由三組 16 列的 RAM（SORT、CLEAR、VP）與 `pack_ctrl` 定義，FSM 依序執行 0 到 `max_addr` 列。",
        "每一列由 `ld_arr` 決定是否讀入新的輸入拍，SORT / CLEAR RAM 決定位元組排列，VP RAM 決定寫到哪個 VP。",
        "`ld_arr` 某列為 0 時，該列不讀輸入（`o_axis_tready` 為 0）。",
        "寫 RAM 時重新載入 `ld_arr` 的移位暫存器。",
    ],
    ("eth_pkt", "vlan"): [
        "每個封包的 `tuser`（`{插入, TCI}`）決定是否插入 VLAN tag。",
        "插入位置是 byte 12：`81 00` + TCI，之後的資料往後移 4 byte，最後可能多送一拍。",
        "Data Plane 的 `tuser` 取自設定 RAM 的 `DP_VLAN`（每個 VP 各自設定）。",
    ],
    ("axis_reg", "skid"): [
        "`tdata` / `tvalid` 與 `tready` 都由暫存器輸出（`SKID = 1`）。",
        "輸出暫存器 `r` 不能載入時，上游送來的一拍存進 `sr`，`skid` 設為 1。",
        "`o_axis_rx_tready = r_axis_ready`，其值恆等於 `!skid`。",
        "`load` 成立時先把 `sr` 搬進 `r`，再接收上游。",
    ],
    ("rrarb", "grant"): [
        "上一拍的得主仍在請求時維持 grant（`gnt_d1`）。",
        "`idle` 為 1 時才挑新的得主；`idle` 由使用端接線決定。",
        "挑新的得主時從 `ptr`（上次得主的下一個）開始找第一個請求。",
    ],
    ("priority_arb", "grant"): [
        "鎖定規則與 `rrarb` 相同：得主仍在請求時維持，不 idle 時不給新的。",
        "挑新的得主時取 index 最小的請求。",
    ],
    ("axis_arb", "arb"): [
        "`pkt_active` 從被選中輸入的第一拍到 `tlast` 為 1，期間不換輸入。",
        "被選中的輸入編號由 `o_axis_idx` 隨資料送出。",
        "`ARB_TYPE` 選擇 `rrarb` 或 `priority_arb`。",
    ],
    ("axis_buffer", "path"): [
        "輸入端 gearbox 放寬到 `CENTER_WIDTH`，輸出端 gearbox 縮回 `OUT_WIDTH`；中間 FIFO 為同時脈或雙時脈。",
        "`WAIT2SEND = 1` 時，讀出端在 FIFO 中有完整封包後才開始讀。",
        "完整封包數由寫入端的封包計數（Gray code）經同步器送到讀出端比較。",
    ],
    ("virtual_port", "flow"): [
        "寫入端每拍依 `select` 取寬向量的一段，寫進該 VP 的雙時脈 FIFO。",
        "讀出端只在 FIFO 不是 almost empty、下游已在讀取，或 FIFO 中已有 frame 結尾時放行 `tvalid`。",
        "FIFO 設定 `NO_BACKPRESSURE`，almost full 送回上游（`pack_tready`）。",
    ],
    ("axis_remove", "vlan"): [
        "`rx_parser` 中的致能條件是 `buf_is_vlan && !buf_is_btx`。",
        "移除 byte 12–15，之後的資料往前補 4 byte，最後一拍可能少一拍。",
        "`o_removed_data` 在 `rx_parser` 中沒有接出；VLAN TCI 由 `rx_parser` 另外從 header 取出（`r_vlan_tci`）。",
    ],
}


# What each value of a condition selects, written from the RTL: (module, parameter or macro) -> markdown.
COND_NOTES = {}

COND_NOTES.update({
    # ---- packetizer_top ----
    ("packetizer_top", "PACKETIZER_ENABLE"): """\
`PACKETIZER_ENABLE` 在 RTL 中有三個值，各自產生不同的資料路徑：

| 值 | 產生的 generate block | 資料路徑 | 排程（ld_arr / max_addr / latency）來源 |
|---|---|---|---|
| `0` | `gen_bypass_vp` ＋ `gen_sw_schedule` | 每個 VP 一個 `virtual_port`，`VP_SIZE = DIN_WIDTH`、`CTRL_WIDTH = 1`、`DYNAMIC_VP = 0`；`ctrl` 直接接 `pack_dvalid`，每拍整個 `DIN_WIDTH` 字寫入 VP FIFO。`dvalid_vp[0] = pack_dvalid`，其餘 VP 只有在 `duplicate`（`pack_ctrl` bit 17）為 1 時才收到同一份資料。沒有排序網路，也沒有 SORT / CLEAR / VP RAM。 | 暫存器：`reg_ld_arr = pack_ctrl[15:0]`、`reg_max_addr = pack_ctrl[23:20]`、`reg_latency = pack_ctrl[27:24]` |
| `1`（非 0 且非 2） | `gen_pack_inst` ＋ `gen_sw_schedule` | `packetizer`：schedule RAM 驅動的 odd-even 排序網路（`SORT_ENABLE_INT`）、CLEAR 欄位與 VP 選擇；每個 row 由 RAM 決定要把哪幾段位元送到哪個 VP。`SORT_ENABLE_INT = (SORT_RESOLUTION == DIN_WIDTH) ? 0 : SORT_ENABLE`。 | 同上，暫存器 |
| `2` | `gen_static_pack_inst` ＋ `gen_static_schedule` | `packetizer_static`：沒有 pattern RAM，排序網路由固定 catalog 決定；`static_pattern_index[5:0]`（`pack_scratch[7:0]`）選 pattern，`PATTERN_MASK` 可在合成時刪掉不用的 pattern。 | 由 catalog 查表；在 `PACK_IDLE` 收到第一拍時鎖存，整個傳輸期間維持；不支援的 ID（ID 0 或被 mask 掉）→ `buf_bypass = 1`，排程改為 `ld_arr = 16'hFFFF`、`max_addr = 0`、`latency = 0`（每個 row 讀一拍） |

三種模式共用的部分：輸入 `axis_buffer`、`pack_ctrl` bit 28（`bypass_packetizer = !bit28`）與 `tuser[0]` 的 bypass 判斷、pack FSM。

`HOLOLINK_top` 以 `SIF_RX_PACKETIZER_EN[i]` 傳入；`SIF_RX_PACKETIZER_EN[i]` 為 0 時，`HOLOLINK_top` 同時把 `VP_COUNT` 設為 1、`VP_SIZE` 設為 32、`SORT_RESOLUTION` 設為 2、`NUM_CYCLES` 設為 1（`HOLOLINK_top.sv` L1465–L1471），為非 0 時使用 `SIF_RX_VP_COUNT` / `SIF_RX_VP_SIZE` / `SIF_RX_SORT_RESOLUTION` / `SIF_RX_NUM_CYCLES[i]`。""",
    ("packetizer", "SORT_ENABLE"): """\
| 值 | RTL 行為 |
|---|---|
| `1` | 每個 cycle（`NUM_CYCLES` 個）產生一個 `odd_even_gen` 排序網路；`sort_sel` 取自 schedule RAM 的第 2 個欄位。輸出每個 `SORT_RESOLUTION` 寬的區段由 `cycle_sel`（RAM 第 1 個欄位）決定：`0` 清為 0，`n` 取第 `n-1` 個 cycle 的排序結果；`tuser[0]`（bypass）時直接取第 0 個排序器的輸出。 |
| `0` | 不產生排序器，`sort_dout` 只是 `sort_din[0]` 打一拍。 |

`packetizer_top` 傳入的是 `SORT_ENABLE_INT = (SORT_RESOLUTION == DIN_WIDTH) ? 0 : SORT_ENABLE`：解析度等於整個輸入寬度時排序沒有意義，排序器不產生。""",
    ("virtual_port", "DYNAMIC_VP"): """\
| 值 | RTL 行為 |
|---|---|
| `1`（Dynamic VP） | `ctrl = {len, start}`：每拍從 `din` 的 `start × RESOLUTION` 位置取 `len × RESOLUTION` 位元，左移接到累積中的資料後面（`cnt` 記錄已累積位元數）；累積滿 `VP_SIZE` 才寫一筆到 FIFO，超出的部分留在 `vp_buffer` 給下一筆。 |
| `0`（Static VP） | `ctrl = {select, commit}`：`commit` 為 1 時把 `din[select × VP_SIZE +: VP_SIZE]` 整段寫入 FIFO；每筆寫入大小固定為 `VP_SIZE`。 |

兩種模式後面的 `axis_buffer`（雙時脈、`NO_BACKPRESSURE = 1`）與 tlast 計數相同。`HOLOLINK_top` 傳入 `PACK_DYN_VP = 0`；`packetizer_top` 的 bypass 路徑也固定 `DYNAMIC_VP = 0`。""",
    ("virtual_port", "DSP_SHIFT"): """\
只在 `DYNAMIC_VP = 1` 時有作用，決定左移器的實作：

| 值 | RTL 行為 |
|---|---|
| `1` | 低 4 位移量用乘法 `din × 2^shift[3:0]`（對應到 DSP），高位移量用 16 位元一步的移位。 |
| `0` | 先用 `select` 取出 `din` 中 `2 × VP_SIZE` 寬的一段，再用一般移位器移 `shift[$clog2(VP_SIZE):0]`。 |""",
    ("packetizer_static", "ENABLED_PATTERNS"): """\
`packetizer_static` 對 64 個 pattern ID 各產生一個 generate block：

| 條件 | 產生的邏輯 |
|---|---|
| `pat_id == 0` 或 `ENABLED_PATTERNS[pat_id] = 1`，且 catalog 的 `PATTERN_ROWS == 0` | `gen_bypass`：輸出直接等於 `sorter_din` 的第一個字。 |
| 同上，`PATTERN_ROWS > 0` | `gen_routed`：每個 row、每個輸出位元由 catalog 的 `SELECT` 指定來源位元（`gen_route`）；超過 row 數或 `SELECT` 超出範圍的位元填 0（`gen_clear`）。輸出 row 由 `pattern_cycle_pipe` 選。 |
| `ENABLED_PATTERNS[pat_id] = 0` | `gen_disabled`：輸出固定為 0。 |

`ENABLED_PATTERNS` = catalog 提供的 pattern 與 `PATTERN_MASK` 的交集；`HOLOLINK_top` 以 `SIF_RX_PCK_PATTERNS`（未定義時為全 1）傳入 `PATTERN_MASK`。""",
    # ---- dp_pkt_top ----
    ("dp_pkt_top", "BUFFER_4K_REG"): """\
決定 config RAM 每個 sensor 16 個 word 的排列與 RoCE buffer 的定址方式（完整對照見本頁「暫存器」的 config RAM 表）：

| 值 | RTL 行為 |
|---|---|
| `1` | config RAM 讀取位址重排表一（`w_cfg_ram_addr[3:0]`：0→6、1→4、2→2、3→3、4→0、5→1、6→5、7→A、8→B、9→8、A→9、B→D）；buffer 以 `roce_buf_start + roce_buf_inc × buf_ptr` 計算位址，`buf_ptr` 在 `roce_buf_ptr_start`～`roce_buf_ptr_end`（word 7）之間循環，最多 4096 個 buffer；write-immediate 為 `{psn[19:0], buf_ptr[11:0]}`；`DUMP_CLK_CYCLES = 7`。 |
| `0` | 重排表二（0→6、1→0、2→C、3→2+buf_ptr[1:0]、4→1、5→7、…）；4 個 buffer 的位址各佔一個 word，由 `roce_buf_mask[3:0]` 選擇下一個啟用的 buffer；write-immediate 為 `{psn[23:0], 6'h0, buf_ptr[1:0]}`；`DUMP_CLK_CYCLES = 5`。 |

模組預設 `0`；`HOLOLINK_top` 傳入 `1`（`HOLOLINK_top.sv` L1561）。""",
    ("dp_pkt_top", "WIDE_DATA"): """\
`WIDE_DATA = (W_DATA > 512)`。

| 值 | RTL 行為 |
|---|---|
| `1` | `round_cur_pkt_len = 0`：封包長度換算成 page 數時不做進位。 |
| `0` | `round_cur_pkt_len = |cur_pkt_len[0 +: CYCLES_TO_PAGES]`：長度低位不為 0 就多算一個 page。 |""",
    ("dp_pkt_top", "N_INPT"): """\
| 條件 | RTL 行為 |
|---|---|
| `N_INPT > 16` | 每個 host 的輸出（含 tlast、tuser、ICRC enable）先經過一級 `axis_reg` 再進 ICRC。 |
| 其他 | 直接連線，沒有額外暫存。 |""",
    # ---- rx_parser / eth_pkt ----
    ("rx_parser", "VLAN_DISABLE"): """\
| 值 | RTL 行為 |
|---|---|
| `0` | 以 byte 12–13 是否為 `0x8100` 判斷 VLAN（`is_vlan`），VLAN 時 Ethernet / IP 欄位全部往後取 4 byte；header 長度 `HDR_BYTES` 含 4 byte VLAN。buffer 之後的 `axis_remove`（`u_vlan_remove`，offset 96、寬 32 位元）在 `buf_is_vlan && !buf_is_btx` 時把 VLAN tag 從資料流中移除。 |
| `1` | `is_vlan = 0`、`vlan_tci = 0`，欄位固定從無 VLAN 的位置取；`HDR_BYTES` 不含 VLAN；沒有 `axis_remove`，buffer 輸出直接往下游。 |

`HOLOLINK_top` 傳入 `VLAN_DISABLE`：定義了 `DISABLE_VLAN` 時為 1，否則 0。""",
    ("rx_parser", "ENABLE_ROCE_ACK"): """\
| 值 | RTL 行為 |
|---|---|
| `1` | 產生 `roce_ack`（QP RAM 掛在 `i_apb_m2s_qp_ram`）：對 RoCE RC write / send 產生 ACK 封包從 `o_ack_axis_*` 送出；`bth_tx_opcode_match` 同時接受 UC send 與 RC write / send。 |
| `0` | ACK 輸出全部為 0，QP RAM 的 APB 回應為 0；`bth_tx_opcode_match` 只接受 UC send。 |

`HOLOLINK_top` 只有在定義了 `SIF_TX_ROCE_RC_ENABLE` 時才傳入 `ENABLE_ROCE_ACK = 1`，否則使用預設 `0`。""",
    ("eth_pkt", "VLAN_DISABLE"): """\
| 值 | RTL 行為 |
|---|---|
| `0` | 仲裁後的封包經 `axis_insert` 插入 4 byte VLAN tag：`{16'h8100, tuser[15:0]}`；是否插入由 `tuser[16]` 決定。 |
| `1` | 仲裁輸出直接接到 `o_axis_*`，不插入 VLAN。 |""",
    # ---- HOLOLINK_top macros ----
    ("HOLOLINK_top", "REG_INST"): """\
| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 頂層有 `o_apb_psel[N-1:0]` 等 APB 埠，內部 APB 匯流排接出給使用者的 N 個 register 區塊；`NUM_REG_INST = N`。 |
| 未定義 | 沒有這組埠，內部回應 `pready / prdata / pserr` 綁 0；`NUM_REG_INST = 0`。 |""",
    ("HOLOLINK_top", "ENUM_EEPROM"): """\
| 狀態 | RTL 行為 |
|---|---|
| 定義 | 產生 `eeprom_info`：開機後經 I2C 讀 EEPROM，提供 MAC 位址、board 版本 / 序號、base IP 與 CRC 檢查結果；APB master 2 由它使用。 |
| 未定義 | 頂層多出 `i_mac_addr`、`i_board_sn`、`i_enum_vld` 三個輸入；`dev_mac_addr` 直接由 `i_mac_addr` 打一拍，序號取 `i_board_sn`，base IP 為 0，`eeprom_ip_addr_vld = 0`。 |""",
    ("HOLOLINK_top", "SENSOR_RX_IF_INST"): """\
| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 頂層有 N 組 sensor RX 埠；產生 N 個 `packetizer_top`、`dp_pkt_top`，以及（定義 `SIF_RX_DATA_GEN` 時）N 個 `data_gen`；`reset_gen` 產生 N 個 `o_sif_rx_rst`。 |
| 未定義 | `NUM_SENSOR_RX = 1` 作為宣告寬度，`sif_rx_clk = 0`；不產生 packetizer / dp_pkt，`dp_axis_*` 全為 0，sensor RX 與 config RAM 的 APB 回應為 0。 |""",
    ("HOLOLINK_top", "SENSOR_TX_IF_INST"): """\
| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 頂層有 N 組 sensor TX 埠；產生 `sensor_tx_pkt_proc`、N 個 `tx_stream_buffer` 與 `pause_gen`；`rx_parser` 的 `N_QP = N`，`stx_is_ready` 來自 `tx_stream_buffer`。 |
| 未定義 | `NUM_SENSOR_TX = 0`、`stx_is_ready = 1`；pause 輸出與 sensor TX 的 APB 回應綁 0。 |""",
    ("HOLOLINK_top", "SPI_INST"): "定義時產生 `spi_ctrl_fsm`（`PERI_RAM_DEPTH` 有定義時傳入 `RAM_DEPTH`）並接出 SPI 埠；未定義時該 APB 位置的 `pready / prdata / pserr` 綁 0。",
    ("HOLOLINK_top", "I2C_INST"): "定義時產生 `i2c_ctrl_fsm`（`PERI_RAM_DEPTH` 有定義時傳入 `RAM_DEPTH`）並接出 I2C 埠；未定義時該 APB 位置的回應綁 0。",
    ("HOLOLINK_top", "UART_INST"): "定義時產生 `uart_ctrl_fsm` 並接出 UART 埠；未定義時該 APB 位置的回應綁 0。",
    ("HOLOLINK_top", "PERI_RAM_DEPTH"): "定義時把值傳給 `spi_ctrl_fsm` / `i2c_ctrl_fsm` 的 `RAM_DEPTH`；未定義時兩者使用各自的預設深度。",
    ("HOLOLINK_top", "EXT_PTP"): """\
| 狀態 | RTL 行為 |
|---|---|
| 未定義 | 產生 `ptp_top`：內部 PTP 時鐘，頂層輸出 `o_ptp_sec`、`o_ptp_nanosec`、`o_pps`；PTP 封包經 `ptp_tx_axis_*` 送出。 |
| 定義 | 不產生 `ptp_top`；頂層改為輸入 `i_ptp_sec`、`i_ptp_nanosec`，直接作為內部時間；`ptp_frac_nano_sec = 0`；`pps` 由 `i_ptp_sec[0]` 變化產生一拍脈衝；PTP TX 與其 APB 回應綁 0。 |""",
    ("HOLOLINK_top", "SYNC_CLK_HIF_APB"): "定義時 `localparam SYNC_CLK_HIF_APB = 1`，否則 0；傳給 `dp_pkt_top` 的 `SYNC_CLK`，表示 host 時脈與 APB 時脈同源。",
    ("HOLOLINK_top", "SYNC_CLK_HIF_PTP"): "定義時 `localparam SYNC_CLK_HIF_PTP = 1`，否則 0，表示 host 時脈與 PTP 時脈同源。",
    ("HOLOLINK_top", "DISABLE_VLAN"): "定義時 `localparam VLAN_DISABLE = 1`，否則 0；傳給每個 `rx_parser` 與 `eth_pkt` 的 `VLAN_DISABLE`（各值的行為見這兩個模組頁）。",
    ("HOLOLINK_top", "N_INIT_REG"): """\
| 狀態 | RTL 行為 |
|---|---|
| 定義（值 N） | 產生 `sys_init`：開機後依 `init_reg` 表經 APB master 1 寫入 N 筆暫存器，完成後 `sys_init_done = 1`。 |
| 未定義 | APB master 1 綁 0；`sys_init_done` 在 APB reset 解除後下一拍就變 1。 |""",
    ("HOLOLINK_top", "BRIDGE_IF_INST"): """\
| 狀態 | RTL 行為 |
|---|---|
| 定義 | Bridge 模式：產生 `axis_buffer`（sensor RX 緩衝）、`routing_table`、`bridge_pkt_proc`，sensor 介面與 host 之間做封包轉送；不產生 `data_gen`、`packetizer_top`、`dp_pkt_top`、sensor TX 路徑；`ptp_tx_axis_tvalid_gated = 0`。 |
| 未定義 | 一般模式：sensor RX 走 packetizer → dp_pkt，sensor TX 走 `sensor_tx_pkt_proc` → `tx_stream_buffer`；bridge 輸出 `btx_axis_*` 綁 0、`brx_axis_tready = 1`；PTP TX 只接到 host 0。 |""",
    ("HOLOLINK_top", "SIF_RX_DATA_GEN"): """\
| 狀態 | RTL 行為 |
|---|---|
| 定義 | 每個 sensor RX 產生一個 `data_gen`；`sen_rx_data_gen_axis_mux[i]`（`data_gen` 的暫存器）為 1 時，packetizer 的輸入改接 `data_gen` 輸出，否則接 `i_sif_axis_*`。 |
| 未定義 | `sen_rx_data_gen_axis_mux = 0`，packetizer 輸入固定為 `i_sif_axis_*`；data_gen 的 APB 回應綁 0。 |""",
    ("HOLOLINK_top", "SIF_RX_PCK_PATTERNS"): "定義時以其值作為每個 sensor RX 的 `PACK_PATTERN_MASKS`，否則全部為 64 位元全 1；傳給 `packetizer_top` 的 `PATTERN_MASK`，只在 `PACKETIZER_ENABLE = 2` 時使用。",
    ("HOLOLINK_top", "SIF_TX_ROCE_RC_ENABLE"): "定義時傳給 `rx_parser` `ENABLE_ROCE_ACK = 1`（產生 `roce_ack`），否則不傳入、使用預設 0。",
    ("HOLOLINK_top", "DISABLE_COE"): """\
決定 `dp_pkt_top` 的 `DIS_COE`（經 `REMOVE_COE` 巨集）：

| 狀態 | `REMOVE_COE` | `dp_pkt_top` 行為 |
|---|---|---|
| 未定義 `SIMULATION` 且定義 `DISABLE_COE` | `1` | COE header 輸入綁 0，header type 的 bit 0 固定為 0（只產生 RoCE 類 header）。 |
| 其他 | `0` | 依 config RAM 選擇 RoCE 或 COE header。 |""",
    ("HOLOLINK_top", "DATAPATH_WIDTH"): "`SIF_RX_WIDTH[i]` 小於 `DATAPATH_WIDTH` 時，`data_gen` 輸出的 tdata / tkeep 高於 `SIF_RX_WIDTH[i]` 的部分補 0。",
    # ---- lib ----
    ("axis_arb", "ARB_TYPE"): """\
| 值 | RTL 行為 |
|---|---|
| `"ROUND_ROBIN"` | 產生 `rrarb`：輪流授權，`gnt_idx` 由仲裁器直接輸出。 |
| 其他（如 `"PRIORITY"`） | 產生 `priority_arb`：編號小的輸入優先；`gnt_idx` 由 one-hot `gnt` 轉換成索引。 |

兩種仲裁器都在封包進行中（`pkt_active`）保持授權，直到 tlast；`STICKY_EN` 傳給兩者。""",
    ("axis_arb", "REG"): "`REG[i] = 1` 時第 i 個輸入先經 `axis_reg`（`SKID[i]` 決定是否有 skid buffer）再進仲裁；`REG[i] = 0` 時直接連線。",
    ("axis_buffer", "DUAL_CLOCK"): """\
| 值 | RTL 行為 |
|---|---|
| `1` | FIFO 用 `dc_fifo_stub`（`in_clk` 寫、`out_clk` 讀）；`WAIT2SEND` 的封包計數以 Gray code 跨時脈同步；`LATENCY_CNT` 的延遲值也經一個深度 8 的 `dc_fifo_stub` 傳遞。 |
| `0` | FIFO 用 `sc_fifo`，讀寫都在 `in_clk`；封包計數與延遲值直接比較，不需同步。 |""",
    ("axis_buffer", "WAIT2SEND"): """\
| 值 | RTL 行為 |
|---|---|
| 非 0 | 寫端計數已寫入的 tlast（`in_pkt_cnt`），讀端計數已送出的封包（`out_pkt_cnt`）；兩者不同才 `clear_to_send = 1`，也就是 FIFO 內有完整封包才開始讀；送完最後一拍時不預取下一包。 |
| `0` | `clear_to_send = 1`，FIFO 非空就讀。 |""",
    ("axis_buffer", "LATENCY_CNT"): """\
| 條件 | RTL 行為 |
|---|---|
| `LATENCY_CNT > 0` | 封包間插入延遲：寫端記錄每包起點的偏移，讀端每包送完後 `wait_latency = 1`，`latency_cnt` 數到 `LATENCY_CNT`（加上偏移）才放行下一包。 |
| `0` | `wait_latency = 0`，不延遲。 |""",
    ("axis_buffer_tx", "DUAL_CLOCK"): "`1` 時 FIFO 用 `dc_fifo_stub`（雙時脈），`0` 時用 `sc_fifo`（單時脈）。`tx_stream_buffer` 傳入 `DUAL_CLOCK = 1`。",
    ("data_sync", "RST_SYNC"): """\
| 值 | RTL 行為 |
|---|---|
| `"TRUE"` | 同步器暫存器使用同步 reset：`always @(posedge clk)` 內判斷 `rst`。 |
| 其他（`"FALSE"`） | 非同步 reset：`always @(posedge clk or posedge rst)`。 |

兩者都是 `SYNC_DEPTH` 級移位，reset 值為 `RESET_VALUE`。""",
    ("reset_gen", "NUM_SENSOR_RX"): "`> 0` 時為每個 sensor RX 時脈產生一個 `reset_sync`（以 `i_sys_rst` 非同步、`o_apb_rst` 同步），輸出 `o_sif_rx_rst[i]`；`0` 時 `o_sif_rx_rst = 0`。`HOLOLINK_top` 傳入 `SENSOR_RX_IF_INST`（未定義時 1）。",
    ("reset_gen", "NUM_SENSOR_TX"): "`> 0` 時為每個 sensor TX 時脈產生一個 `reset_sync`，輸出 `o_sif_tx_rst[i]`；`0` 時 `o_sif_tx_rst = 0`。`HOLOLINK_top` 傳入 `SENSOR_TX_IF_INST`（未定義時 0）。",
    # ---- generic macros ----
    (None, "ASSERT_ON"): "定義時產生 assertion 相關邏輯（如 `axis_checker` instance 或 SVA），只用於驗證；未定義時這些邏輯不存在。各板級 `HOLOLINK_def.svh` 都未定義。",
    (None, "SIMULATION"): "模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。",
})

COND_NOTES.update({
    ("glb_ctrl_top", "UUID_VAL"): "`UUID_VAL != 0` 時，狀態暫存器 `uuid_0`～`uuid_3` 依序為 `UUID_VAL` 的 [31:0]、[63:32]、[95:64]、[127:96]；`UUID_VAL = 0` 時這四個暫存器不被指定（維持狀態暫存器的預設值）。",
    ("eeprom_info", "DV_REDUCED"): "定義時 `SCALE_TIMERS_BY = 11`，否則 0；用於縮短內部計時器（如 `FIVE_MS_CNT` 等等待時間）以加快模擬。",
    ("eth_pkt", "W_DATA"): """\
決定 PTP Delay_Req 偵測（`o_del_req_val`）從輸出資料的哪個位置取欄位：

| 條件 | RTL 行為 |
|---|---|
| `W_DATA == 64` | EtherType 在 `tdata[47:32]`、message type 在 `tdata[51:48]`（第 2 拍），配合 `sop_r`。 |
| `W_DATA >= 128` | EtherType 在 byte 12–13、message type 在 byte 14 的低 4 位（第 1 拍），配合 `sop`。 |
| 其他 | `is_ptp_del_req = 0`、`o_del_req_val = 0`。 |

兩者都要求輸出來源索引 `out_idx == 4`。""",
    ("dp_pkt_top", "W_DATA"): """\
| 條件 | RTL 行為 |
|---|---|
| `W_DATA >= 512` | 產生 `cycle_32byte = (roce_buf_len == 32)`：buffer 長度為 32 byte 時，以單一拍完成封包，DMA 長度固定 32，header 使用 `*_TKEEP_32B`。其他寬度 `cycle_32byte = 0`。 |
| `W_DATA <= 16` | header 與資料直接各自成拍（`dwh = hdr_axis_tdata`、`dwd = dp_axis_tdata_r`）。 |
| 其他（`W_DATA > 16`） | header 最後一拍與資料第一拍合併：依 `hif_is_1722b`（COE）、`hif_is_data_wr_imm`（RoCE write-immediate）或一般 RoCE 選擇對應的 pad 寬度拼接。 |""",
    ("apb_intc_top", "N_SENSOR_TX"): "`N_SENSOR_TX > 0` 時產生一個 `apb_switch`（1 master → `N_SENSOR_TX` slave）把 sensor TX 位址區分給各通道；`0` 時 `o_apb_m2s_sen_tx` 全部為 0。",
    ("apb_intc_top", "N_EXT_APB"): "`N_EXT_APB > 0` 時第一層 switch 的第 1～`N_EXT_APB` 個輸出接到頂層的使用者 APB 埠（`o_apb_psel[i]` 各自一條，其餘訊號取第 0 個），回應來自 `i_apb_pready / prdata / pserr`；`0` 時使用者 APB 輸出全部為 0。",
    ("streaming_cdc", "DST_FREQ/SRC_FREQ"): """\
| 條件 | RTL 行為 |
|---|---|
| `SRC_FREQ <= DST_FREQ` | 目的端不慢於來源端：只要目的端 ready（已同步）且 FIFO 未 almost-full，`src_valid` 每拍為 1。 |
| `SRC_FREQ > DST_FREQ` | 來源端較快：以相位累加器 `phase_accumulator + PHASE_INCREMENT` 的進位作為 `src_valid`，限制寫入速率不超過目的端；不 ready 時累加器清 0。 |""",
    ("s_apb_reg", "SAME_CLK/SYNC_CLK"): """\
每個 control / status 暫存器依時脈關係產生不同的跨域方式：

| 條件 | control（APB → `i_pclk`） | status（`i_pclk` → APB） |
|---|---|---|
| `SAME_CLK` | 直接連線 | 直接連線 |
| `SYNC_CLK`（非 `SAME_CLK`） | 在 `i_pclk` 打一拍（reset 值 `RST_VAL`） | 在 `i_aclk` 打一拍 |
| 其他 | `reg_cdc`，以 `reg_wdval` 為更新事件 | `reg_cdc`，每拍更新（`i_a_val = 1`） |""",
    ("axis_to_vec", "AXI_DWIDTH/DATA_WIDTH"): "`DATA_WIDTH < AXI_DWIDTH` 時向量只取第一拍的低 `DATA_WIDTH` 位，位元組數由該範圍的 tkeep 計數；否則由多拍資料累積成向量。",
    ("vec_to_axis", "REG_DATA"): "`REG_DATA = 1` 時，在 `AXI_IDLE` 狀態把輸入向量鎖存到 `r_data`，之後各拍從鎖存值切出；`0` 時直接使用輸入向量。",
    ("axis_drop", "DWIDTH/VAL_BITS"): "`VAL_BITS == DWIDTH`（保留部分剛好是整拍）時，狀態機在丟棄 `DROP_CYCLES` 拍後進入 `STATE_SEND_EVEN` 直接輸出輸入資料；否則需把前後兩拍拼接後輸出。",
    ("lfsr_hc", "DATA_WIDTH"): "依 `DATA_WIDTH`（8 / 16 / 32 / 64）選擇一組展開後的 XOR 方程式計算 `lfsr_c`，每拍處理 `DATA_WIDTH` 位元；只有列出的寬度有實作。",
    ("prbs_lfsr_hc", "DATA_WIDTH"): "依 `DATA_WIDTH` 選擇一組展開後的 PRBS XOR 方程式，每拍產生 `DATA_WIDTH` 位元；只有列出的寬度有實作。",
    ("sc_fifo", "RST_SYNC"): "`\"TRUE\"` 時指標、計數與旗標暫存器使用同步 reset（`always @(posedge clk)`），否則使用非同步 reset。",
    ("sc_fifo", "BUF_DEPTH/MEM_STYLE"): """\
| 條件 | 記憶體 |
|---|---|
| `MEM_STYLE == "LUT"`，或 `"AUTO"` 且 `BUF_DEPTH < 128` | `DISTRIBUTED_RAM`：`lut_mem` |
| `MEM_STYLE == "BLOCK"`，或 `"AUTO"` 且 `BUF_DEPTH >= 128` | `BLOCK_RAM`：`blk_mem` |""",
    ("dc_fifo_generic", "RST_SYNC"): "`\"TRUE\"` 時產生 `cdc_reset_handshake`：兩端 reset 互相握手完成後才 `wr_init_done / rd_init_done`；指標與旗標用同步 reset，指標同步器 `data_sync` 也用同步 reset。其他值時 init_done 固定為 1，暫存器用非同步 reset。",
    ("dc_fifo_generic", "BUF_DEPTH/FIFO_DEPTH/MEM_STYLE"): "與 `sc_fifo` 相同：`MEM_STYLE` 為 `\"LUT\"` 或 `\"AUTO\"` 且深度小於 128 時用分散式 RAM，`\"BLOCK\"` 或 `\"AUTO\"` 且深度不小於 128 時用 block RAM。",
    ("dp_ram", "MEM_STYLE"): "`MEM_STYLE == \"LUT\"` 時 A、B 兩埠使用 `lut_mem`，`\"BLOCK\"` 時使用 `blk_mem`。",
    ("dp_ram", "RAM_TYPE"): "`RAM_TYPE == \"TRUE\"`（true dual-port）時 B 埠可讀可寫；其他值時 B 埠只讀（simple dual-port）。",
    ("apb_switch", "N_MPORT"): "`N_MPORT == 1` 時 master 索引固定為 0，直接把該 master 的請求依位址轉給對應 slave；多個 master 時需經仲裁選出 `apb_midx`。",
    ("apb_switch", "MERGE_COMPLETER_SIG/N_MPORT"): """\
| 條件 | 回應訊號的產生方式 |
|---|---|
| `MERGE_COMPLETER_SIG` | 所有 slave 的 `pserr / pready / prdata` 以 OR 合併（未被選中的 slave 回應為 0）。 |
| `N_MPORT != 1`（且不合併） | 依目前 slave `apb_sidx` 與狀態機選擇回應；timeout 時 `pserr = 1`、`pready = 1`、`prdata = 32'hBADADD12`。 |""",
    ("rrarb", "PORT_EN"): "SVA 區塊：`PORT_EN[r] = 1` 的輸入才檢查請求會撤銷、授權鎖定等 assertion。",
    ("rrarb", "STICKY_EN"): "SVA 區塊：`STICKY_EN = 0` 時額外檢查「有授權必有請求」。",
    ("priority_arb", "PORT_EN"): "SVA 區塊：`PORT_EN[r] = 1` 的輸入才檢查請求會撤銷、授權鎖定等 assertion。",
    ("priority_arb", "STICKY_EN"): "SVA 區塊：`STICKY_EN = 0` 時額外檢查「有授權必有請求」。",
    ("axis_checker", "STBL_CHECK"): "為 1 時檢查 tvalid 為 1 而 tready 為 0 時，下一拍 tvalid / tlast / tdata / tkeep / tuser 不變。",
    ("axis_checker", "NLST_BT_B2B"): "為 1 時檢查封包中間（非 tlast）tvalid 連續、tkeep 全 1，tlast 拍的 tkeep 非 0 且為連續低位元。",
    ("axis_checker", "FV_ASSERT_ON"): "定義時加入形式驗證用的 assumption / assertion。",
    ("axis_checker", "AXI_TKEEP/MIN_PKTL_CHK/PKT_MIN_LENGTH"): "`MIN_PKTL_CHK` 為 1 且一拍寬度小於 `PKT_MIN_LENGTH` 時，檢查封包長度不小於 `PKT_MIN_LENGTH` byte。",
    ("axis_checker", "AXI_TKEEP/MAX_PKTL_CHK/PKT_MAX_LENGTH"): "`MAX_PKTL_CHK` 為 1 且一拍寬度小於 `PKT_MAX_LENGTH` 時，檢查封包長度不大於 `PKT_MAX_LENGTH` byte。",
    ("axis_gearbox", "DIN_WIDTH/DOUT_WIDTH"): """\
| 條件 | RTL 行為 |
|---|---|
| `DOUT_WIDTH == DIN_WIDTH` | 直接連線。 |
| `DOUT_WIDTH > DIN_WIDTH` | 放大：累積多拍輸入組成一拍輸出。 |
| `DOUT_WIDTH < DIN_WIDTH` | 縮小：一拍輸入拆成多拍輸出。 |""",
    ("axis_gearbox", "EVEN_MULTIPLE"): "寬度為整數倍時（`EVEN_MULTIPLE`），以比例 `MW_RATIO` 與計數器 `cnt` 直接定位每拍的位置；非整數倍時改用位元累積緩衝處理餘數。",
    ("axis_hdr", "DWIDTH/HDR_DATA_BITS/HDR_WIDTH"): """\
| 條件 | header 與資料的拼接 |
|---|---|
| `HDR_WIDTH < DWIDTH` | header 與第一段資料在同一拍：`{資料低位, header}`。 |
| `HDR_DATA_BITS != DWIDTH`（header 多拍且最後一拍未滿） | 前幾拍純 header，最後一拍 `{資料低位, header 剩餘}`，之後資料需錯位拼接。 |
| `HDR_DATA_BITS == DWIDTH` | header 最後一拍剛好填滿，下一拍起資料不需錯位（`APPEND_DATA_EVEN`）。 |""",
    ("packetizer", "CTRL_WIDTH_VP/W_USER"): "`CTRL_WIDTH_VP == 2` 且 `W_USER > 2` 時，每個 VP 的寫入選擇改由 `tuser[3:2]` 等於 VP 編號決定；否則由 schedule RAM 的 VP 欄位決定，`duplicate` 為 1 時所有 VP 都寫入。兩者在 `bp_wr_en` 時都寫 VP0。",
    ("odd_even_gen", "PIPE_DEPTH/SORT_DEPTH"): "排序網路每 `PIPE_DEPTH` 級（或 `SORT_DEPTH == 1` 時每級）插入一級暫存器，資料、bypass 與選擇訊號一起打拍；其餘級為組合邏輯。",
    ("dp_pkt", "WIDE_DATA"): "`WIDE_DATA = 1` 時封包長度換算 page 數不進位；`0` 時長度低位不為 0 就多算一個 page。",
    ("packetizer_static", "PATTERN_ROWS"): "見上一節 `ENABLED_PATTERNS`：catalog 的 `PATTERN_ROWS == 0` 產生 bypass，否則產生逐位元的路由。",
    ("packetizer_static", "FLAT_DIN_WIDTH/PATTERN_ROWS/SELECT/row"): "見上一節 `ENABLED_PATTERNS`：在 row 數內且 `SELECT < FLAT_DIN_WIDTH` 的輸出位元接到 `sorter_din[SELECT]`，其餘填 0。",
    ("axis_remove", "REMOVE_IS_ENCAPSULATED/REMOVE_IS_FIRST_CYCLE/REMOVE_IS_MULTI_CYCLE"): """\
這組 generate 依移除欄位在資料拍中的位置選擇各狀態的資料拼接方式。相關 localparam：

| localparam | 定義 |
|---|---|
| `REMOVE_IS_EVEN_START` | `BIT_OFFSET == 0`：欄位從某拍的 bit 0 開始 |
| `REMOVE_IS_EVEN_FILL` | `(BIT_OFFSET + REMOVE_WIDTH) % AXI_DWIDTH == 0`：欄位結束於拍邊界 |
| `REMOVE_IS_ENCAPSULATED` | 欄位完全在一拍內且不從 bit 0 開始 |
| `REMOVE_IS_MULTI_CYCLE` | 欄位跨越超過一拍 |
| `REMOVE_IS_FIRST_CYCLE` | `REMOVE_OFFSET < AXI_DWIDTH`：欄位在第一拍 |
| `REMOVE_FITS_IN_FIRST_CYCLE` | 在第一拍且不跨拍 |
| `REMOVE_ENDS_ON_CYCLE_BOUNDARY` | 移除後的剩餘位元剛好對齊拍邊界 |

本組：欄位在第一拍、完全被包住且不跨拍時，`d_reg_fill` 由前一拍去掉欄位後的前後兩段拼成；其他情況直接用暫存的最後一拍。""",
    ("axis_remove", "REMOVE_ENDS_ON_CYCLE_BOUNDARY/REMOVE_IS_EVEN_START"): "穩定狀態（`S_REG_STEADY`）的資料：欄位從 bit 0 開始且結束於拍邊界時直接用輸入；只有結束於拍邊界時用前一拍的剩餘部分；否則把輸入低位與前一拍剩餘部分拼接。",
    ("axis_remove", "REMOVE_IS_EVEN_FILL/REMOVE_IS_EVEN_START/REMOVE_IS_MULTI_CYCLE"): "第一拍（`S_REG_FIRST`）的資料：欄位從 bit 0 開始時等同穩定狀態；欄位結束於拍邊界且不跨拍時為 `{輸入接續部分, 前一拍欄位前的位元}`；其他情況用一般的 `d_reg`。",
    ("axis_remove", "REMOVE_IS_ENCAPSULATED/REMOVE_IS_MULTI_CYCLE"): "欄位被包在一拍內且不跨拍時，`S_REG_FIRST_ENCAP` 的資料為 `{輸入低位, 欄位之後的位元, 欄位之前的位元}`；其他情況用一般的 `d_reg`。",
    ("axis_remove", "REMOVE_FITS_IN_FIRST_CYCLE"): "欄位在第一拍且不跨拍時，在該拍直接把 `i_axis_rx_tdata[BIT_OFFSET +: REMOVE_WIDTH]` 存入 `r_removed_data`；其他情況逐拍收集被移除的資料。",
    ("axis_remove", "REG"): "`REG = 1` 時輸出再經一級暫存器；`0` 時直接輸出。",
    ("axis_insert", "OFFSET_NEXT_CYCLE"): """\
相關 localparam（與 `axis_remove` 對稱）：`INSERT_IS_EVEN_START`（`BIT_OFFSET == 0`）、`INSERT_IS_EVEN_FILL`（插入後結束於拍邊界）、`INSERT_IS_ENCAPSULATED`（插入欄位在一拍內且不從 bit 0 開始）、`INSERT_IS_MULTI_CYCLE`（跨多拍）、`OFFSET_NEXT_CYCLE`（插入後原資料往下一拍錯位的位元數）。

本組：`OFFSET_NEXT_CYCLE == 0` 時插入後資料不錯位，`d_reg_data` 直接用前一拍；否則為 `{輸入低 OFFSET_NEXT_CYCLE 位, 前一拍高位}`。""",
    ("axis_insert", "INSERT_IS_EVEN_FILL/INSERT_IS_EVEN_START/INSERT_IS_MULTI_CYCLE"): "決定插入開始拍與整拍插入：不從 bit 0 開始且（結束於拍邊界或跨多拍）時 `d_data_insert = {插入資料低位, 原資料 BIT_OFFSET 以下}`；跨多拍或（從 bit 0 開始且結束於拍邊界）時 `d_insert_full` 逐拍取插入資料的整拍；跨多拍且兩端都不對齊時 `d_insert_last` 為 `{輸入低位, 插入資料最後一段}`。其他情況為原資料。",
    ("axis_insert", "INSERT_IS_EVEN_START"): "插入從 bit 0 開始時，`d_insert_data = {輸入低 LAST_BITS 位, 插入資料最高 LAST_BITS 位}`；否則為原資料。",
    ("axis_insert", "INSERT_IS_ENCAPSULATED/INSERT_IS_MULTI_CYCLE"): "插入欄位在一拍內且不跨拍時，該拍為 `{原資料高位, 插入資料, 原資料 BIT_OFFSET 以下}`；其他情況為原資料。",
    ("axis_to_vec", ""): "在 `D_CYCLES` 個 `data_buffer` 的 generate 迴圈中：第 0 個 buffer 只在 `cnt == 0` 時載入新資料，不受 `clear_r` 影響；其餘 buffer 在 `clear_r` 時清 0，否則在 `cnt == i` 時載入。",
})


# Longer mechanism text for logic pages: (module, logic id or "default") -> markdown.
LOGIC_MORE = {}

_E = "https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/"
LOGIC_MORE.update({
    ("eth_pkt", "default"): f"""\
本層邏輯圍繞仲裁器 `u_data_cmd_arb`（`axis_arb`，`ARB_TYPE = "PRIORITY"`，`SKID = 5'b01011`）的前後。

### 輸入 0 的背靠背間隔（[L98–L108]({_E}eth_pkt/eth_pkt.sv#L98-L108)）

`data0_tlast_r` 在輸入 0 的 tlast 成交後拉高一拍（且不連續兩拍）。這一拍中，輸入 0 的 `tvalid` 送進仲裁器前被遮掉（`i_axis_tvalid_mux[0] = tvalid[0] & ~data0_tlast_r`），回給上游的 `tready[0]` 也被遮掉。結果是輸入 0 每個封包結束後至少空一拍，仲裁器可在這一拍改選其他輸入。

### PTP 送出通知（[L136–L149]({_E}eth_pkt/eth_pkt.sv#L136-L149)）

仲裁輸出的封包最後一拍成交、且來源索引 `arb_idx == 1` 時，`o_ptp_val` 拉高一拍。

### 下游停滯時丟棄（[L157–L193]({_E}eth_pkt/eth_pkt.sv#L157-L193)）

| 訊號 | 行為 |
|---|---|
| `tready_cnt` | 暫存級 `u_arb_axis_reg` 的 ready（`w_arb_axis_tready`）為 0 時每拍加 1，數到全 1 後停住；ready 為 1 時清 0。寬度 16 位（`SIMULATION` 時 12 位）。 |
| `drop_pkt` | `tready_cnt` 為全 1 時下一拍為 1。 |
| `arb_axis_tready` | `drop_pkt` 為 1 時強制為 1：仲裁器輸出持續被接受，但資料不進暫存級，等於丟棄。 |
| `sop` / `sop_r` | 追蹤輸出端是否在封包第一拍；`sop_r` 是延一拍的版本，供 64 位元資料寬度的 Delay_Req 偵測使用。 |
| `o_pkt_inc` | 暫存級接受一個封包的最後一拍時拉高一拍（送出封包計數）。 |

### 輸出

仲裁輸出經 `u_arb_axis_reg` 暫存，來源索引一起帶著（`arb_pipe[0]`）。之後依 `VLAN_DISABLE` 直接輸出或插入 VLAN tag（見模組頁「條件分支」）；`o_del_req_val` 依資料寬度從輸出資料判斷 PTP Delay_Req。""",
    ("sensor_tx_pkt_proc", "default"): f"""\
### 前處理（每個 host 埠一份，[L72–L118]({_E}sensor_tx/sensor_tx_pkt_proc.sv#L72-L118)）

1. `stx_axis_drop`（`axis_drop`）：丟掉封包開頭 `HDR_BYTES` byte 的 header（Ethernet / IP / UDP / BTH）。`i_dest_info[56:49]`（目的 QP 的 [8:1]）放在 `tuser` 跟著資料走，下游 `tready` 固定 1。
2. `stx_axis_drop_tail`（`axis_drop_tail`）：丟掉封包最後 4 byte（ICRC），`tuser` 一樣跟著走。

### 分流（本層邏輯，[L125–L148]({_E}sensor_tx/sensor_tx_pkt_proc.sv#L125-L148)）

每個 sensor TX 輸出 `i` 是一個 `always_comb`：預設全 0；逐一檢查每個 host 埠 `j`，若 `raw_axis_tuser[j] == i + 1` 且 `raw_axis_tvalid[j]`，就把該 host 埠的 tvalid / tdata / tlast / tkeep 接到輸出 `i`（`tuser` 輸出為 0）。迴圈中後面的 `j` 會覆蓋前面的，所以多個 host 埠同時送往同一個 sensor 時取編號最大者。

| QP[8:1] | 送往 |
|---|---|
| 1 | sensor TX 0 |
| 2 | sensor TX 1 |
| … | … |
| 0 或大於 `NUM_SENSOR` | 不送往任何輸出 |

沒有 tready 回壓：輸出的 tready 不影響前處理。""",
    ("tx_stream_buffer", "default"): f"""\
### 控制暫存器欄位（[L184–L192]({_E}sensor_tx/tx_stream_buffer.sv#L184-L192)）

| 欄位 | 名稱 | 作用 |
|---|---|---|
| `ctrl_reg[0][0]` | `tx_data_output_ena` | 允許輸出；為 0 時 seen 旗標、水位與溢位記錄全部清除 |
| `ctrl_reg[0][1]` | `pause_ena` | 允許產生 pause |
| `ctrl_reg[0][2]` | `prog_thresh_ena` | 上升沿時載入軟體門檻 |
| `ctrl_reg[0][4]` | `stat_rst` | 清除水位與溢位記錄 |
| `ctrl_reg[0][8]` | `dbg_ena_output` | 同步到 sensor 時脈後直接放行 FIFO 輸出 |
| `ctrl_reg[1]` / `[2]` | `sw_almost_full_thresh` / `sw_almost_empty_thresh` | 軟體門檻 |
| `ctrl_reg[3]` | `host_pause_mapping` | 哪些 host 埠收到 pause |
| `ctrl_reg[4][15:0]` | pause quanta | 寫過（值改變過）之後 `o_pause_quanta` 用這個值，否則為 `16'hFFFF` |

### 門檻與旗標（`i_hif_clk`，[L196–L237]({_E}sensor_tx/tx_stream_buffer.sv#L196-L237)）

- 門檻 reset 值：almost-full = `FIFO_DEPTH × 3/4`，almost-empty = `FIFO_DEPTH / 4`；`prog_thresh_ena` 上升沿時換成軟體值。
- `buffer_afull = buffer_count >= almost_full_thresh`，`buffer_aempty = buffer_count <= almost_empty_thresh`（各打一拍）。
- `afull_seen`：輸出允許期間第一次到 almost-full 後保持 1，直到 `tx_data_output_ena` 清 0；經 `u_afull_seen_sync` 同步到 sensor 時脈。

### 預填（[L146]({_E}sensor_tx/tx_stream_buffer.sv#L146)）

`axis_buffer_tx_tready = (afull_seen_sync & i_axis_tready) || dbg_ena_output_sync`：FIFO 第一次填到 almost-full 之前不讀出（預填），之後依 sensor 端 `tready` 讀出；debug 位元可直接放行。

### Pause 遲滯（[L258–L276]({_E}sensor_tx/tx_stream_buffer.sv#L258-L276)）

`pause_ena` 時：`buffer_afull` → `pause = 1`；`buffer_aempty` → `pause = 0`；介於兩門檻之間保持原值。`o_eth_pause = pause` 送到 `host_pause_mapping` 為 1 的 host 埠，`o_stx_is_ready = !pause` 回給 `rx_parser`。

### 統計（[L278–L325]({_E}sensor_tx/tx_stream_buffer.sv#L278-L325)）

| 狀態暫存器 | 內容 |
|---|---|
| `stat_reg[0]` | `high_watermark`：輸出允許後 `buffer_count` 的最大值 |
| `stat_reg[1]` | `low_watermark`：`afull_seen` 之後的最小值；計數歸 0 時重設為全 1 |
| `stat_reg[2]` | `{{saw_overflow, saw_underflow}}`：`afull_seen` 之後計數到達 `FIFO_DEPTH-1` / 0 |

另有 `second_cnt`：APB 時脈下每 `HALF_SECOND` 拍翻轉一次 `heartbeat`。""",
})


# 功能綜觀 of a module page: module -> markdown.
OVERVIEW = {}
# What a sub-block does inside its parent: (parent, instance) or (parent, "*" + module) -> markdown.
SUBBLOCK = {}

OVERVIEW["packetizer_top"] = """\
每個 sensor RX 通道一份，位於 sensor RX 介面與 `dp_pkt_top` 之間。輸入是感測器時脈（SIF）下的一條 AXIS 串流，一個 AXIS 封包就是一個 frame；輸出是 host 時脈（HIF）下 `VP_COUNT` 條 AXIS 串流（Virtual Port，VP），每個 VP 之後由 `dp_pkt_top` 各自封包化送往 host。

本模組做三件事：

1. **位元重排**：把感測器的打包格式（例如 CSI-2 RAW10 / RAW12）在位元層級重新排列。方式由合成參數 `PACKETIZER_ENABLE` 決定：`0` 不重排、`1` 可程式化排序網路（設定 RAM）、`2` 固定 pattern 查表。
2. **分配到 VP 並跨時脈**：依排程把資料寫入一或多個 VP；VP 內的 FIFO 把資料從 SIF 時脈搬到 HIF 時脈。
3. **frame 邊界與背壓**：偵測 frame 第一拍（SOF）送給 `dp_pkt_top` 記錄時間；限制同時在途的 frame 結尾數，並在 VP 快滿時停止接收輸入。

控制與統計經 APB 暫存器（`u_reg_map`）：`pack_ctrl` 設定排程與 bypass，`pack_ram_addr` / `pack_ram_data` 寫設定 RAM，`pack_scratch` 選固定 pattern。"""

SUBBLOCK.update({
    ("packetizer_top", "u_reg_map"): "本模組的 APB 暫存器。控制字：`pack_scratch`（固定 pattern ID）、`pack_ram_addr`、`pack_ram_data`、`pack_ctrl`（`ld_arr`、`pad_enable`、`duplicate`、`max_addr`、`latency`、啟用位元）；狀態字：輸入 `tvalid` 拍數與 frame 數。APB 時脈寫入，輸出端（`i_pclk`）接 SIF 時脈，控制字直接給排程 FSM 與資料路徑使用。",
    ("packetizer_top", "u_wr_en_sync"): "把設定 RAM 的寫入脈衝從 APB 時脈同步到 SIF 時脈。寫入 `pack_ram_data`（offset 0x08）的 APB 交易在 APB 時脈產生單拍脈衝 `wr_en_r`；這個 3 級同步器把它送到 SIF 時脈。本層取同步後訊號的下降緣 `wr_en_fall` 作為設定 RAM 的寫入致能，送進 `packetizer_inst`。",
    ("packetizer_top", "u_sof_sync"): "把 frame 開始脈衝從 SIF 時脈同步到 HIF 時脈。SIF 時脈下的 frame 開始脈衝 `sif_sof` 轉成 HIF 時脈的單拍脈衝，輸出為 `o_sof`（所有 VP 共用同一個）。`dp_pkt_top` 的 `dp_pkt_ts` 用它記錄 frame 開始時的 PTP 時間。",
    ("packetizer_top", "u_eof_sync"): "把 VP 0 的 frame 結束脈衝從 HIF 時脈同步回 SIF 時脈。VP 0 在 HIF 時脈送出 frame 最後一拍時（`out_is_last`）產生脈衝，同步回 SIF 時脈後讓 `last_buf` 減 1。`last_buf` 計算已收進來、還沒從 VP 0 送出的 frame 結尾數，到 2 時輸入端暫停接收。",
    ("packetizer_top", "packetizer_static_inst"): "`PACKETIZER_ENABLE = 2` 時的資料路徑。依 `pack_scratch` 選定的固定 pattern，把最近幾拍輸入中的位元逐一路由到輸出位置，再寫入各 VP（VP 在它內部）。該 pattern 的排程長度（`latency`、`max_addr`、`ld_arr`）也由它查表後回傳給排程 FSM，取代 `pack_ctrl` 的對應欄位。",
    ("packetizer_top", "packetizer_inst"): "`PACKETIZER_ENABLE = 1` 時的資料路徑。內含設定 RAM（由 `wr_en_fall` 與 `pack_ram_addr` 寫入），每一列記錄：排序網路如何置換位元、輸出各段取最近哪一拍、寫入哪個 VP。排程 FSM 每拍給出列號與有效旗標，它依該列產生輸出並寫入 VP（VP 在它內部）。",
    ("packetizer_top", "bypass_vp"): "`PACKETIZER_ENABLE = 0` 時每個 VP 一份 `virtual_port`。資料不重排：`pack_dvalid` 為 1 的每一拍把整個輸入字寫入 VP。VP 0 一律寫入；其他 VP 只有 `pack_ctrl` 的 `duplicate` 為 1 時才寫入同一份資料。",
    ("packetizer_top", "logic:rx"): "接收輸入、追蹤 frame 邊界並產生輸入背壓。`pkt_active` 表示正在 frame 中，`sif_sof` 是 frame 第一拍；`last_buf` 計數在途的 frame 結尾。`o_axis_tready` 由三者決定：在途 frame 結尾未滿 2、VP 沒有快滿、排程 FSM 這拍要讀輸入。`pack_ctrl` 的啟用位元為 0 時，所有輸入拍都標成 bypass。",
    ("packetizer_top", "logic:fsm"): "依排程逐拍控制資料路徑。它決定三件事：要不要從輸入讀一拍、目前在排程的第幾列、送進資料路徑的這一拍是否有效。依據是 `ld_arr`（每列是否讀新輸入）、`max_addr`（排程列數減 1）、`latency`（先累積幾拍）；固定 pattern 模式改用查表值。狀態為 IDLE、WAIT、RUN、WAIT2、PATTERN、PAD：line 結束時以 PATTERN 跑完剩下的列，`pad_enable` 時以 PAD 把 line 的輸出補到 64 byte 的倍數。",
})

OVERVIEW["HOLOLINK_top"] = """\
Holoscan Sensor Bridge IP 的頂層。一邊是 `HOST_IF_INST` 個 host 乙太網路埠（AXIS，`i_hif_axis_*` / `o_hif_axis_*`），另一邊是感測器介面（sensor RX、sensor TX）與周邊（SPI、I2C、UART、GPIO）。

資料與控制分成幾條路徑：

| 路徑 | 方向 | 經過的子區塊 |
|---|---|---|
| 感測器資料上傳 | sensor RX → host | （`data_gen`）→ `packetizer_top` → `dp_pkt_top` → `eth_pkt` |
| 感測器資料下傳 | host → sensor TX | `rx_parser` → `sensor_tx_pkt_proc` → `tx_stream_buffer`；`pause_gen` 依 buffer 水位送 PAUSE |
| 控制平面 | host ↔ 暫存器 | `rx_parser` → `rx_ls_parser`（ECB 讀寫、ARP / ping、BOOTP、事件）→ `apb_intc_top` → 各模組 APB 暫存器；回應經 `eth_pkt` |
| 時間同步 | host ↔ PTP | `rx_parser` → `ptp_top` → `eth_pkt`；PTP 時間經 `streaming_cdc` 送到 host 與 APB 時脈 |
| Bridge 模式 | 封包轉送 | 定義 `BRIDGE_IF_INST` 時改用 `bridge_pkt_proc` / `routing_table`，取代 packetizer 與 sensor TX 路徑 |

開機時 `reset_gen` 產生各時脈域的 reset，`sys_init` 依表寫入初始暫存器，`eeprom_info` 讀出 MAC / IP 等板級資訊；兩者都完成後 `init_done` 拉高，host 輸入才開始被接收。哪些子區塊存在由 `HOLOLINK_def.svh` 的巨集決定（見「條件分支」）。"""

SUBBLOCK.update({
    ("HOLOLINK_top", "u_rst_gen"): "產生各時脈域的同步 reset。輸入是非同步的系統 reset 與軟體 reset（`i_cfg_rst`），對 HIF、APB、PTP 與每個 sensor RX / TX 時脈各產生一個在該時脈下解除的 reset。",
    ("HOLOLINK_top", "rx_parser"): "每個 host 埠一份，解析從 host 收到的封包並分流。依 Ethernet / IP / UDP / RoCE 欄位把封包送往：控制平面（`rx_ls_parser`）、PTP（`ptp_top`）、sensor TX（`sensor_tx_pkt_proc`）、bridge（`bridge_pkt_proc`）；RoCE ACK 送往 `eth_pkt`。`stx_is_ready` 為 0 時不接收 sensor TX 資料。",
    ("HOLOLINK_top", "u_rx_ls_parser"): "控制平面（low-speed）封包處理。處理 ECB 暫存器讀寫（成為 APB master 1 存取全部暫存器）、ARP / ICMP ping、BOOTP、周邊事件通知，回應封包送往 `eth_pkt`；也輸出本機 IP 位址 `dev_ip_addr` 給 `rx_parser` 與 `dp_pkt_top`。",
    ("HOLOLINK_top", "u_sys_init"): "開機時的暫存器初始化。依 `init_reg` 表以 APB master 寫入 `N_INIT_REG` 筆暫存器，完成後 `sys_init_done` 拉高。",
    ("HOLOLINK_top", "u_init_done_sync"): "把 APB 時脈下的 `init_done` 同步到 HIF 時脈（`init_done_hif_clk`）。它為 0 時 `o_hif_axis_tready` 為 0，`rx_parser` 的輸入 `tvalid` 也被遮掉，host 封包不被接收。",
    ("HOLOLINK_top", "u_apb_intc"): "APB 互連。把各 APB master（ECB 的 `rx_ls_parser`、`sys_init`、`eeprom_info`）的存取，依位址分到各模組的暫存器：全域控制、周邊、PTP、每個 host 埠、每個 sensor RX / TX，以及頂層的使用者 APB 埠。",
    ("HOLOLINK_top", "u_ptp_top"): "IEEE 1588 PTP 時鐘。從 `rx_parser` 收 PTP 封包、經 `eth_pkt` 送出 PTP 封包，維護秒與奈秒時間（`ptp_sec`、`ptp_nano_sec`）並輸出到頂層。只在未定義 `EXT_PTP` 時存在。",
    ("HOLOLINK_top", "u_glb_ctrl"): "全域控制、狀態暫存器與 GPIO。輸出全域控制字 `hsb_ctrl` 給頂層邏輯，狀態字含 UUID；GPIO 的輸出值與方向也由它的暫存器設定。",
    ("HOLOLINK_top", "u_eeprom_info"): "開機時經 I2C 讀取板上 EEPROM，取得 MAC 位址、序號、base IP 等板級資訊，並檢查 CRC。讀取在 `sys_init_done` 之後進行，使用 APB master 2。只在定義 `ENUM_EEPROM` 時存在。",
    ("HOLOLINK_top", "u_eeprom_ip_addr_vld_sync"): "把 EEPROM 讀出的 IP 位址有效旗標從 APB 時脈同步到 HIF 時脈，送給 `rx_ls_parser`。",
    ("HOLOLINK_top", "u_eth_pkt"): "每個 host 埠一份，把所有要送往 host 的封包來源以優先順序仲裁成一條輸出串流：感測器資料（`dp_pkt_top`）、PTP、RoCE ACK、控制平面回應、PAUSE、bridge。可選擇插入 VLAN tag，並輸出送出封包計數與 PTP 送出通知。",
    ("HOLOLINK_top", "u_ptp_hif_cdc"): "把 PTP 時間（秒 + 奈秒，80 位元）從 PTP 時脈連續搬到 HIF 時脈，給 `dp_pkt_top`（frame 時間戳）與 `rx_ls_parser` 使用。",
    ("HOLOLINK_top", "u_ptp_apb_cdc"): "把 PTP 時間從 PTP 時脈連續搬到 APB 時脈，供頂層邏輯與 APB 時脈下的模組使用。",
    ("HOLOLINK_top", "spi_ctrl_inst"): "SPI 主控制器。軟體經 APB 寫入命令與資料緩衝，由它產生 SPI 交易；完成時送事件給 `rx_ls_parser`。只在定義 `SPI_INST` 時存在。",
    ("HOLOLINK_top", "i2c_ctrl_inst"): "I2C 主控制器。軟體經 APB 寫入命令與資料緩衝，由它產生 I2C 交易；完成時送事件給 `rx_ls_parser`。只在定義 `I2C_INST` 時存在。",
    ("HOLOLINK_top", "uart_ctrl_inst"): "UART 控制器，含收發 FIFO 與流量控制（CTS / RTS）；事件送給 `rx_ls_parser`。只在定義 `UART_INST` 時存在。",
    ("HOLOLINK_top", "u_axis_sif_rx_buffer"): "Bridge 模式下每個感測器介面一份的輸入緩衝：把感測器時脈、`SIF_RX_WIDTH` 寬的串流轉成 HIF 時脈、`HOST_WIDTH` 寬，存滿完整封包才送出（`WAIT2SEND = 1`）。",
    ("HOLOLINK_top", "u_routing_table"): "Bridge 模式的 MAC 位址表。記錄每個 MAC 位址屬於哪個 host 埠或感測器介面，供 `bridge_pkt_proc` 查詢轉送目的地。",
    ("HOLOLINK_top", "u_bridge_pkt_proc"): "Bridge 模式的封包轉送：把感測器介面收到的封包送往 host 埠、把 host 收到的封包送往感測器介面，目的地由 `routing_table` 查表決定。",
    ("HOLOLINK_top", "u_sen_rx_data_gen"): "每個 sensor RX 一份的測試資料產生器（PRBS 等）。暫存器選擇時，`packetizer_top` 的輸入由感測器改接到它。只在定義 `SIF_RX_DATA_GEN` 時存在。",
    ("HOLOLINK_top", "packetizer_top_inst"): "每個 sensor RX 一份。把感測器串流在位元層級重新排列、分到一或多個 Virtual Port，並從感測器時脈跨到 HIF 時脈；同時輸出 frame 開始脈衝 `sif_sof`。",
    ("HOLOLINK_top", "u_dp_pkt_top"): "感測器資料的封包化。把所有 Virtual Port 的資料切成 RoCEv2（或 1722B CoE）封包，加上 Ethernet / IP / UDP / BTH 等 header 與 ICRC，依 config RAM 決定目的 host 與 buffer；frame 結束時另送 metadata 封包。",
    ("HOLOLINK_top", "u_sensor_tx_pkt_proc"): "host 往 sensor TX 的資料前處理：去掉封包 header 與 ICRC，依目的 QP 分到對應的 sensor TX 通道。",
    ("HOLOLINK_top", "u_tx_stream_buffer"): "每個 sensor TX 一份的輸出緩衝：從 HIF 時脈跨到感測器時脈，預填到 almost-full 後開始送出；依水位產生 PAUSE 請求與 `stx_is_ready`。",
    ("HOLOLINK_top", "u_pause_gen"): "每個 host 埠一份，在 `tx_stream_buffer` 要求時產生乙太網路 PAUSE 封包，送往 `eth_pkt`。",
    ("HOLOLINK_top", "logic:glue"): "頂層自己的 assign / always：選出本機 MAC 位址（EEPROM 或頂層輸入）、產生 `init_done`、外部 PTP 時間的接入、PAUSE 請求的合併等。",
})

SUBBLOCK.update({
    # rx_parser
    ("rx_parser", "u_reg_map"): "本模組的 APB 暫存器。狀態字是各類封包的接收統計；控制字中的 RoCE ACK 設定（`cfg_ack_ctrl`）送給 `u_roce_ack`。",
    ("rx_parser", "axis_to_hdr"): "把封包開頭 `HDR_BYTES` byte 收集成一個 header 向量（`hdr`），供 `u_roce_ack` 取出 BTH 等欄位產生 ACK。",
    ("rx_parser", "ipv4_buffer"): "每個封包一筆的 1 位元 FIFO：存 IPv4 header checksum 是否錯誤。header 解析完成時寫入，輸出端讀出封包時（`hdr_rden`）同步讀出，作為丟包判斷之一。",
    ("rx_parser", "fcs_buffer"): "每個封包一筆的 2 位元 FIFO：在輸入封包最後一拍寫入 `{低速路徑快滿, FCS 錯誤}`，輸出端讀出封包時同步讀出，用來決定該封包是否丟棄。",
    ("rx_parser", "hdr_buffer"): "每個封包一筆的 header 結果 FIFO：存解析出的分類旗標與欄位（`hdr_din`）。輸出端以它的非空作為「有封包可讀」，讀出後決定這個封包送往哪個輸出。",
    ("rx_parser", "u_roce_ack"): "RoCE RC 的 ACK 產生器：依收到封包的 BTH（QP、PSN、opcode）與 QP RAM 的狀態產生 ACK 封包，從 `o_ack_axis_*` 送往 `eth_pkt`。只在 `ENABLE_ROCE_ACK = 1` 時存在。",
    ("rx_parser", "u_axis_inp_buffer"): "封包資料緩衝。輸入封包整包存入（`WAIT2SEND = 1`，存完整個封包才可讀），讓 header 解析先完成；讀出時依 `hdr_buffer` 的分類送往 sensor TX、PTP、bridge 或低速路徑。輸入端沒有背壓（`NO_BACKPRESSURE = 1`）。",
    ("rx_parser", "u_vlan_remove"): "從讀出的封包中移除 4 byte VLAN tag（位於 byte 12–15），只對帶 VLAN 的封包作用。只在 `VLAN_DISABLE = 0` 時存在。",
    ("rx_parser", "u_axis_out_buffer"): "低速（控制平面）路徑的緩衝與寬度轉換：把要送往 `rx_ls_parser` 的封包從 `AXI_DWIDTH` 轉成 8 位元。只寫入分類為低速、且沒有被標記為「緩衝快滿」的封包；快滿旗標回送給 `fcs_buffer` 記錄。",
    ("rx_parser", "u_ls_axis_reg"): "低速輸出的暫存級，把資料、tlast、tuser、tkeep 一起打一拍後輸出到 `o_ls_axis_*`。",
    # eth_pkt
    ("eth_pkt", "u_reg_map"): "本模組的 APB 暫存器：控制字給本層邏輯（資料封包間隔、MAC 逾時等設定），狀態字是送出統計。",
    ("eth_pkt", "u_data_cmd_arb"): "優先權仲裁器：在所有送往這個 host 埠的封包來源中選出一個，以封包為單位授權（tlast 前不換），同時輸出被選中的來源索引。",
    ("eth_pkt", "u_arb_axis_reg"): "仲裁輸出的暫存級，資料與來源索引一起打一拍；下游停滯過久時，本層邏輯強制它的 ready 為 1 以丟棄資料。",
    ("eth_pkt", "u_vlan_add"): "在封包的 byte 12 處插入 4 byte VLAN tag（`0x8100` + `tuser` 的 TCI），只對 `tuser[16]` 為 1 的封包作用。只在 `VLAN_DISABLE = 0` 時存在。",
    ("eth_pkt", "u_ins_axis_reg"): "插入 VLAN 之後的輸出暫存級，與來源索引一起輸出。只在 `VLAN_DISABLE = 0` 時存在。",
    # dp_pkt_top
    ("dp_pkt_top", "u_reg_map"): "每個 host 埠一份的 APB 暫存器：控制字給 header FSM（啟用、封包長度等設定），狀態字是該 host 埠的送出統計。",
    ("dp_pkt_top", "dp_data_inst"): "每個 host 埠一份的 payload 切割器。從獲得授權的輸入（Virtual Port）讀出目前封包長度（`cur_pkt_len`）的資料，產生 payload 串流與 tlast，同時以 `lfsr_hc` 計算 payload 的 CRC，並回報該輸入是否已失去 frame 同步。",
    ("dp_pkt_top", "u_dp_pkt_ts"): "frame 開始時間戳。每個輸入的 `i_sof` 到來時記下當時的 PTP 時間，header FSM 讀取（`ram_rd`）被授權輸入的時間戳，放進 metadata 封包。",
    ("dp_pkt_top", "u_config_ram"): "config RAM（APB 可讀寫）：每個 sensor 輸入 16 個 word，記錄目的 MAC / IP / UDP port、QP、RoCE buffer 位址與長度等。header FSM 在每個封包開始前讀取被授權輸入的設定。",
    ("dp_pkt_top", "axis_sif_arb"): "在有資料待送的輸入（`sif_req`）之間輪流授權；header FSM 閒置（`arb_idle`）時才換下一個，授權索引決定這次封包屬於哪個輸入。",
    ("dp_pkt_top", "hdr_formation"): "依 header FSM 給的欄位組出封包 header（RoCEv2：Ethernet / IP / UDP / BTH / RETH，或 1722B CoE），以 AXIS 輸出；header 組完前 `hdr_is_busy` 為 1。",
    ("dp_pkt_top", "u_axis_reg"): "每個 host 埠一份、在 ICRC 之前的暫存級。只在 `N_INPT > 16` 時存在，其他情況直接連線。",
    ("dp_pkt_top", "u_roce_icrc"): "每個 host 埠一份：計算 RoCEv2 的 ICRC 並附加在封包尾端（`crc_en` 為 0 的封包，例如 1722B，不附加），輸出到 `o_axis_*`。",
})

SUBBLOCK.update({
    # rx_ls_parser
    ("rx_ls_parser", "u_inp_axis_arb"): "在多個 host 埠的低速輸入之間仲裁，選出一個封包同時送給 ARP / ping、ECB 與 BOOTP 三個處理器；各處理器依封包內容判斷是否由自己處理。",
    ("rx_ls_parser", "u_arp_ping_pkt_proc"): "回應 ARP 請求與 ICMP echo（ping）：比對目的位址為本機時，產生完整的回應封包。",
    ("rx_ls_parser", "ecb_rdwr_ctrl_inst"): "ECB（暫存器讀寫）命令處理器。解析 host 送來的讀寫命令，以 APB master 存取 IP 內的暫存器，再產生回應封包的 payload 與 header 欄位。",
    ("rx_ls_parser", "u_bootp"): "BOOTP 用戶端：週期性送出 BOOTP request 宣告本機（含板級資訊與版本），收到 reply 時取得 IP 位址並輸出為 `o_dev_ip_addr`。",
    ("rx_ls_parser", "u_evt_int"): "周邊事件通知：`i_evt_vec` 中的事件（例如 I2C / SPI 交易完成）依 APB 設定觸發，產生帶時間戳的通知封包送往 host。",
    ("rx_ls_parser", "u_out_axis_arb"): "在四個回應來源（ARP / ping、ECB、BOOTP、事件）之間仲裁，選出的封包連同它的 header 資訊送往 `u_axis_hdr`。",
    ("rx_ls_parser", "u_axis_hdr"): "依選中來源給的 header 欄位，在 payload 前面組上 Ethernet / IP / UDP（以及 RoCE 的 BTH 類）header；ARP / ping 已是完整封包，不加 header。",
    ("rx_ls_parser", "u_roce_icrc"): "計算 ICRC 並附加在需要的回應封包尾端。",
    ("rx_ls_parser", "u_axis_buffer"): "回應封包的輸出緩衝，存滿整包後送出，並帶著目的 host 埠索引；本層邏輯依索引把封包送到對應的 `o_axis_*`。",
    # ptp_top
    ("ptp_top", "u_reg_map"): "PTP 的 APB 暫存器：設定 profile（1588 / gPTP、E2E / P2P）、domain、DPLL 參數、平均係數；狀態字收集各子區塊的量測值（offset、mean delay、計時器）。",
    ("ptp_top", "u_tx_vld_pulse_sync"): "把外部送出時間戳有效脈衝 `i_ptp_tx_ts_vld` 同步到 PTP 時脈，送給 `u_ptp_dly`。",
    ("ptp_top", "u_ptp_ingress"): "從 host 收到的 PTP 封包中取出 PTP 訊息部分（去掉前面的 header），並記錄接收時間。",
    ("ptp_top", "u_ptp_parser"): "解析 PTP 訊息：依 messageType 分出 Sync、Follow_Up、Delay_Resp、Pdelay 類訊息，取出時間戳、correctionField、source port 等欄位，檢查 domain 與 profile。",
    ("ptp_top", "u_ptp_timer"): "本地 PTP 時鐘（秒 + 奈秒 + 小數奈秒）。每拍依頻率調整值 `fa_adj` 前進；收到 Sync 時可直接載入主時鐘時間（`sync_ld`）。",
    ("ptp_top", "u_ptp_sync"): "處理 Sync / Follow_Up：記錄 t1（主時鐘送出時間）與 t2（本地接收時間），首次同步時載入時鐘，並觸發送出 Delay_Req。",
    ("ptp_top", "u_ptp_dly"): "延遲量測：產生 Delay_Req（E2E）或 Pdelay_Req（P2P）訊息，記錄 t3 / t4（或 Pdelay 的四個時間戳），交給 `u_ptp_calc`。",
    ("ptp_top", "u_ptp_calc"): "由四個時間戳計算 mean path delay 與 offset from master（`ofm`），含移動平均，輸出給 DPLL。",
    ("ptp_top", "u_dpll"): "數位鎖相迴路：以 offset 為誤差，計算本地時鐘的頻率 / 相位調整值 `fa_adj` 送給 `u_ptp_timer`。",
    ("ptp_top", "u_ptp_egress"): "把要送出的 PTP 訊息組成完整封包（加上 Ethernet / IP / UDP header），從 `o_axis_*` 送往 `eth_pkt`。",
    # bridge_pkt_proc
    ("bridge_pkt_proc", "u_reg_map"): "bridge 的 APB 暫存器：轉送設定與統計。",
    ("bridge_pkt_proc", "u_axis_hif_rx_buffer"): "每個 host 埠一份的接收緩衝：存下 host 送來的封包，等目的地決定後送往感測器介面或其他 host 埠。",
    ("bridge_pkt_proc", "dest_buffer"): "每個 host 埠一份、每個封包一筆的目的地 FIFO：存 `rx_parser` 查得的目的埠，與封包資料一起讀出。",
    ("bridge_pkt_proc", "u_rrarb_host"): "輪流授權要送往 host 埠的來源。",
    ("bridge_pkt_proc", "u_rrarb_sensor"): "輪流授權要送往感測器介面的來源，並輸出授權索引。",
    ("bridge_pkt_proc", "u_axis_hif_tx_buffer"): "每個 host 埠一份的送出緩衝：收集感測器介面或其他 host 埠轉來的封包，送往 `o_hif_axis_*`。",
    ("bridge_pkt_proc", "axis_ptp_mask"): "每個感測器介面一份：轉送 PTP 封包時，依 `ptp_mask` 改寫封包中的指定位元組（例如 PTP 欄位）。",
    ("bridge_pkt_proc", "u_axis_sif_tx_buffer"): "每個感測器介面一份的送出緩衝，輸出到 `o_sif_axis_*`。",
    ("bridge_pkt_proc", "ptp_del_req_buffer"): "記錄感測器端送出的 PTP Delay_Req，供本層邏輯在轉送 Delay_Resp 時比對回應的對象。",
    # routing_table
    ("routing_table", "axis_to_destmac"): "每個感測器輸入一份：收集封包開頭的 header，取出來源 MAC 位址，並判斷是否為 PTP Delay_Req。",
    ("routing_table", "u_rrarb_host"): "在多個 host 埠的查表請求（`i_mac_req`）之間輪流授權，一次處理一個查詢。",
    ("routing_table", "u_rrarb_sensor"): "在多個感測器輸入的來源 MAC 之間輪流授權，被選中的 MAC 寫入 CAM（`wr_idx` 為該輸入編號）。",
    ("routing_table", "routing_cam"): "MAC 位址的 CAM（深度 `DEPTH`）：寫入時記錄 MAC → 感測器輸入編號，讀取時以目的 MAC 查出對應的輸入。",
})

SUBBLOCK.update({
    # ecb_rdwr_ctrl
    ("ecb_rdwr_ctrl", "u_reg_map"): "ECB 的 APB 暫存器：統計字，以及回應封包的 RoCE header 內容（`roce_hdr_data`）。",
    ("ecb_rdwr_ctrl", "u_axis_buffer"): "ECB 命令封包的緩衝。收到的命令封包先存入，本層邏輯逐筆讀出命令（位址、資料），讀出的暫存器值也經由它組回回應的 payload。",
    ("ecb_rdwr_ctrl", "ecb_to_axis_rdresp"): "把回應的固定欄位（命令、序號、狀態碼等）從向量轉成 AXIS 拍，作為回應封包的開頭。",
    ("ecb_rdwr_ctrl", "ecb_to_axis_roce_hdr"): "命令以 RoCE 封包送來時，把 RoCE header（來自 `u_reg_map`）轉成 AXIS 拍，放在回應封包前面。",
    ("ecb_rdwr_ctrl", "*data_sync"): "HIF 時脈（封包處理）與 APB 時脈（暫存器存取）之間的同步器：`u_apb_ctrl_sync` 把「送出 APB 命令」送到 APB 時脈，`u_cmd_addr_sync` 送命令位址與資料，`u_apb_stat_sync` 把「命令完成 / 錯誤」送回 HIF 時脈，`u_rddata_sync` 把讀回的資料送回 HIF 時脈。",
    # bootp
    ("bootp", "u_ctrl_cdc_apb"): "把 PTP 時間與 PPS 從外部時脈搬到本模組時脈，放進 BOOTP 封包的 vendor 欄位。",
    ("bootp", "bootp_to_axis"): "把 BOOTP request 的固定部分（UDP / BOOTP 欄位，含本機 MAC）從向量轉成 AXIS 拍。",
    ("bootp", "u_hsb_stat_sync"): "把 `i_hsb_stat`（裝置狀態）同步到本模組時脈，放進 vendor 欄位。",
    ("bootp", "bootp_vend_to_axis"): "把 vendor 欄位（板級資訊、版本、狀態、PTP 時間等）轉成 AXIS 拍，接在 BOOTP 固定部分之後。",
    ("bootp", "axis_to_ciaddr"): "收集收到的 BOOTP reply header，本層邏輯從中取出分配給本機的 IP 位址。",
    # ctrl_bus_evt_int
    ("ctrl_bus_evt_int", "*data_sync"): "時脈之間的同步器：`data_glitch_filter` 把事件向量同步到本模組時脈，`timeout_sync_inst` 把逾時設定送給 FSM，`evt_vec_timeout_sync_inst` 與 `fsm_timeout_sync_inst` 把逾時與錯誤狀態送回暫存器。",
    ("ctrl_bus_evt_int", "u_reg_map"): "事件中斷的 APB 暫存器：事件致能、逾時、目的 UDP port 等設定，以及錯誤 / 逾時狀態。",
    ("ctrl_bus_evt_int", "int_det_sync_inst"): "偵測到事件時的脈衝（`int_det_apb`），同步後觸發 `u_ctrl_bus_evt_fsm`。",
    ("ctrl_bus_evt_int", "u_ctrl_bus_evt_fsm"): "事件觸發後依 config RAM 執行一串 APB 操作（例如讀出周邊狀態），結果寫入事件 FIFO。",
    ("ctrl_bus_evt_int", "u_ctrl_evt_fifo"): "事件內容 FIFO：存待送出的事件資料，本層邏輯讀出後交給 `int_to_axis` 組成通知封包。",
    ("ctrl_bus_evt_int", "int_to_axis"): "把一筆事件資料從向量轉成 AXIS 拍，從 `o_int_axis_tx_*` 送出。",
    # ctrl_bus_evt_fsm
    ("ctrl_bus_evt_fsm", "u_config_ram"): "事件處理程序 RAM（APB 可寫）：每個事件對應一串 APB 讀寫命令，FSM 依序讀出執行。",
    ("ctrl_bus_evt_fsm", "u_reg_fifo"): "暫存待處理的事件向量。",
    ("ctrl_bus_evt_fsm", "u_priority_arb"): "同時有多個事件時，選出編號最小的事件先處理。",
    # arp_ping_pkt_proc
    ("arp_ping_pkt_proc", "u_axis_in_reg"): "輸入暫存級，把 ARP、ping、loopback 等輸入合併成一條並打一拍。",
    ("arp_ping_pkt_proc", "axis_to_ciaddr"): "收集輸入封包的 header 成向量，供產生回應 header（交換來源 / 目的位址）。",
    ("arp_ping_pkt_proc", "hdr_to_axis"): "把改寫後的回應 header 轉回 AXIS 拍。",
    ("arp_ping_pkt_proc", "u_axis_reg"): "輸出暫存級：回應 header 之後接原封包的其餘內容，輸出到 `o_axis_*`。",
    # roce_icrc
    ("roce_icrc", "axis_drop_hdr"): "去掉 ICRC 不涵蓋的封包開頭（Ethernet header），只把要計算 CRC 的部分往下送。",
    ("roce_icrc", "axis_mask_data"): "把 ICRC 規定要遮蔽的欄位（IP TTL / TOS / checksum、UDP checksum、BTH 保留位元等）改成全 1。",
    ("roce_icrc", "u_axis_reg_crc"): "CRC 計算前的暫存級。",
    ("roce_icrc", "eth_crc_inst"): "並行 CRC-32 計算：每拍依 `crc_s` 與資料算出 `crc_next`。",
    ("roce_icrc", "crc_buffer"): "每個封包一筆：存算好的 ICRC，等原封包讀到結尾時取出附加。",
    ("roce_icrc", "u_axis_reg_ftr"): "原封包（未遮蔽、未去 header）的暫存級，與 CRC 計算路徑並行。",
    ("roce_icrc", "axis_append_ftr"): "在原封包尾端附加 4 byte ICRC（`crc_en` 為 0 的封包不附加），輸出到 `o_axis_tx_*`。",
    # roce_ack
    ("roce_ack", "err_fifo"): "每個封包一筆：記錄 PSN / QP 檢查是否錯誤，供 `rx_parser` 決定是否丟棄該封包。",
    ("roce_ack", "roce_ack_to_axis"): "把 ACK 封包的內容（header 欄位與 AETH）從向量轉成 AXIS 拍。",
    ("roce_ack", "u_host_qp_ram"): "host QP RAM（APB 可讀寫）：每個 QP 的對方位址、期望 PSN 等，產生 ACK 時讀出。",
    ("roce_ack", "u_roce_icrc"): "計算 ACK 封包的 ICRC 並附加在尾端。",
    ("roce_ack", "u_axis_out_buffer"): "ACK 封包的輸出緩衝，輸出到 `o_axis_*`。",
    # sensor_tx_pkt_proc
    ("sensor_tx_pkt_proc", "stx_axis_drop"): "每個 host 埠一份：去掉封包開頭 `HDR_BYTES` byte 的 header；目的 QP 的 [8:1] 放在 `tuser` 跟著資料往下走。",
    ("sensor_tx_pkt_proc", "stx_axis_drop_tail"): "每個 host 埠一份：去掉封包最後 4 byte（ICRC）。",
    # tx_stream_buffer
    ("tx_stream_buffer", "u_sensor_tx_data_regs"): "本模組的 APB 暫存器：輸出致能、pause 致能、軟體門檻、pause 對應的 host 埠、pause quanta；狀態字為水位與溢位記錄。",
    ("tx_stream_buffer", "u_afull_seen_sync"): "把「已預填到 almost-full」旗標從 HIF 時脈同步到感測器時脈；同步後才允許 FIFO 讀出。",
    ("tx_stream_buffer", "u_axis_tx_buffer"): "雙時脈資料 FIFO：HIF 時脈寫入、感測器時脈讀出，並做寬度轉換（`HOST_DWIDTH` → `SENSOR_DWIDTH`）；目前的資料量 `buffer_count` 給本層邏輯。",
    ("tx_stream_buffer", "u_dbg_en_sync"): "把 debug 輸出致能同步到感測器時脈；為 1 時不等預填直接放行 FIFO 輸出。",
    # pause_gen
    ("pause_gen", "pause_to_axis"): "把 PAUSE 封包（目的 MAC `01-80-C2-00-00-01`、opcode、quanta 等）從向量轉成 AXIS 拍輸出。",
    # data_gen
    ("data_gen", "u_s_data_gen_apb_reg"): "資料產生器的 APB 暫存器：模式、長度、致能，以及 `o_data_gen_axis_mux`（是否以產生器取代感測器輸入）。",
    ("data_gen", "u_prbs_lfsr_hc"): "PRBS 產生器：每拍依目前狀態算出下一組 `DATA_WIDTH` 位元的偽隨機資料。",
    ("data_gen", "u_axis_buffer"): "產生的資料先存入緩衝，再以 AXIS 輸出到 `o_axis_*`。",
    # spi_ctrl_fsm / i2c_ctrl_fsm
    ("spi_ctrl_fsm", "u_reg_map"): "SPI 控制器的 APB 暫存器：除頻值、命令長度、致能等設定，以及忙碌 / 完成狀態。",
    ("spi_ctrl_fsm", "data_buffer"): "資料緩衝 RAM：APB 寫入要送出的資料，SPI 讀回的資料也寫回這裡供 APB 讀取。",
    ("spi_ctrl_fsm", "spi"): "SPI 位元層：依設定產生 CS、SCLK，逐位元移出 / 移入 SDIO 資料。",
    ("i2c_ctrl_fsm", "u_reg_map"): "I2C 控制器的 APB 暫存器：除頻值、裝置位址、讀寫長度等設定，以及忙碌 / 完成 / NACK 狀態。",
    ("i2c_ctrl_fsm", "data_buffer"): "資料緩衝 RAM：APB 寫入要送出的資料，I2C 讀回的資料也寫回這裡供 APB 讀取。",
    ("i2c_ctrl_fsm", "i2c_ctrl_byte_inst"): "I2C byte 層：產生 START / STOP、逐位元收送一個 byte 與 ACK，驅動 SCL / SDA 的 open-drain 致能。",
})

SUBBLOCK.update({
    # uart_ctrl_fsm
    ("uart_ctrl_fsm", "u_reg_map"): "UART 的 APB 暫存器：鮑率除數、資料位元數、同位、停止位元、流量控制、中斷致能等設定，以及 FIFO 與錯誤狀態。",
    ("uart_ctrl_fsm", "tx_fifo"): "送出 FIFO：APB 寫入的資料依序存入，`uart_core` 每送完一個字元讀出下一個。",
    ("uart_ctrl_fsm", "rx_fifo"): "接收 FIFO：`uart_core` 收到的字元寫入，APB 讀取時讀出。",
    ("uart_ctrl_fsm", "uart_core"): "UART 位元層：依鮑率除數產生取樣時序，送出 / 接收起始位元、資料、同位與停止位元，並偵測 frame / 同位錯誤與雜訊。",
    ("uart_ctrl_fsm", "uart_int_pulse_gen"): "把各中斷狀態（接收非空、錯誤等）的上升沿轉成脈衝，合成 `uart_interrupt` 輸出。",
    # glb_ctrl_top / sys_init / reset_gen
    ("glb_ctrl_top", "u_reg_map"): "全域控制的 APB 暫存器：控制字輸出為全域控制、GPIO 輸出值與方向；狀態字為版本、UUID 與 GPIO 輸入。",
    ("sys_init", "u_reg_init"): "APB master：依序取出 `init_addr` / `init_data`，對每筆發出一次 APB 寫入，全部完成後回報 `init_done`（錯誤時 `init_err`）。",
    ("reset_gen", "*reset_sync"): "每個時脈域一份的 reset 同步器（APB、HIF、PTP、sensor RX、sensor TX）：reset 非同步進入，在該時脈下同步解除。",
    # apb_intc_top
    ("apb_intc_top", "*apb_switch"): "APB 位址解碼與多工：每個 switch 依位址把上游存取分到下游的一組 slave（第一層分大區塊，第二層再分到各 host 埠、sensor RX / TX、周邊、RoCE 等），並把被選中 slave 的回應送回；逾時時回應錯誤。",
    ("apb_intc_top", "u_apb_ff_lvl2"): "第一層與第二層 switch 之間的 APB 暫存級，切斷長路徑的時序。",
    # streaming_cdc
    ("streaming_cdc", "u_dst_ready_sync"): "把目的端可接收（`dst_ready`）同步到來源時脈。",
    ("streaming_cdc", "u_dc_fifo_stub"): "雙時脈 FIFO：來源時脈寫入每筆資料，目的時脈讀出並輸出 `o_dst_data` / `o_dst_valid`。",
    # axis_buffer
    ("axis_buffer", "u_axis_in_gearbox"): "輸入端的寬度轉換：`IN_DWIDTH` 轉成 FIFO 的寬度。",
    ("axis_buffer", "axis_buffer_cdc"): "`DUAL_CLOCK = 1` 時的資料 FIFO：輸入時脈寫、輸出時脈讀。",
    ("axis_buffer", "axis_buffer_sc"): "`DUAL_CLOCK = 0` 時的資料 FIFO：單一時脈。",
    ("axis_buffer", "u_pkt_cnt_sync"): "`WAIT2SEND` 且雙時脈時，把寫入端的封包計數（Gray code）同步到讀出端，用來判斷 FIFO 內是否有完整封包。",
    ("axis_buffer", "latency_buffer"): "`LATENCY_CNT > 0` 時存每個封包的延遲偏移；雙時脈時用 `dc_fifo_stub`，單時脈時用 `sc_fifo`。",
    ("axis_buffer", "u_latency_cdc"): "把延遲計數從輸出時脈送回輸入時脈。",
    ("axis_buffer", "u_axis_reg"): "FIFO 讀出端的暫存級（可設定是否有 skid buffer）。",
    ("axis_buffer", "u_axis_out_gearbox"): "輸出端的寬度轉換：FIFO 寬度轉成 `OUT_DWIDTH`。",
    # axis_buffer_tx
    ("axis_buffer_tx", "u_axis_in_gearbox"): "輸入端的寬度轉換。",
    ("axis_buffer_tx", "axis_buffer_cdc"): "`DUAL_CLOCK = 1` 時的資料 FIFO（雙時脈），並輸出水位與計數。",
    ("axis_buffer_tx", "axis_buffer_sc"): "`DUAL_CLOCK = 0` 時的資料 FIFO（單時脈）。",
    ("axis_buffer_tx", "u_pkt_cnt_sync"): "寫入端每收完一個封包產生脈衝，同步到讀出端計數。",
    ("axis_buffer_tx", "u_axis_reg"): "FIFO 讀出端的暫存級。",
    ("axis_buffer_tx", "u_axis_out_gearbox"): "輸出端的寬度轉換。",
    # s_apb_reg / s_apb_ram
    ("s_apb_reg", "u_ctrl_cdc"): "時脈不同源時（非 `SAME_CLK` 也非 `SYNC_CLK`）的跨時脈暫存器：控制字以 APB 寫入事件為更新點送到使用端時脈；狀態字每拍從使用端時脈送回 APB 時脈。",
    ("s_apb_ram", "u_wr_en_sync"): "把 APB 時脈的寫入致能同步到使用端時脈。",
    ("s_apb_ram", "u_rd_en_sync"): "把 APB 時脈的讀取致能同步到使用端時脈。",
    ("s_apb_ram", "u_rdy_sync"): "把使用端完成的訊號同步回 APB 時脈，產生 `pready`。",
    # small lib
    ("axis_remove", "u_axis_reg"): "輸出暫存級：移除欄位後的資料、tkeep、tlast 打一拍輸出。",
    ("axis_arb", "u_in_axis_reg"): "兩種用途、同名的 `axis_reg`：在輸入端，`REG[i] = 1` 時第 i 個輸入的暫存級；在輸出端，仲裁結果（資料與來源索引）的暫存級。",
    ("axis_arb", "axis_arb"): "仲裁器本體：`ARB_TYPE = \"ROUND_ROBIN\"` 時為 `rrarb`（輪流），否則為 `priority_arb`（編號小者優先）；封包進行中保持授權。",
    ("pulse_sync", "u_cdc_reset_handshake"): "兩端 reset 解除的握手：兩邊都完成後才開始傳遞脈衝。",
    ("pulse_sync", "src_pulse_to_dst_sync"): "來源端每個脈衝翻轉一次電位（toggle），這個同步器把電位送到目的時脈，目的端偵測變化還原成脈衝。",
    ("cdc_reset_handshake", "dst_ack_to_src_sync"): "把目的端的確認送回來源時脈。",
    ("cdc_reset_handshake", "dst_ready_to_src_sync"): "把目的端就緒送回來源時脈，作為 `o_src_init_done`。",
    ("cdc_reset_handshake", "src_ready_to_dst_sync"): "把來源端就緒送到目的時脈。",
    ("axis_hdr", "u_axis_reg"): "輸出暫存級：header 與 payload 拼接後的資料打一拍輸出。",
    ("dc_fifo_stub", "u_dc_fifo"): "實際的雙時脈 FIFO 實作；`dc_fifo_stub` 只是把參數與埠轉接過去。",
    ("dc_fifo_generic", "u_cdc_reset_handshake"): "`RST_SYNC = \"TRUE\"` 時存在：讀寫兩端 reset 解除的握手，完成前 FIFO 不接受讀寫。",
    ("dc_fifo_generic", "*data_sync"): "Gray code 指標同步器：`wr_ptr_sync_inst` 把寫指標送到讀時脈（判斷空），`rd_ptr_sync_inst` 把讀指標送到寫時脈（判斷滿）；兩種 `RST_SYNC` 分支各有一組。",
    ("apb_switch", "rrarb_inst"): "多個 APB master 同時存取時，輪流選出一個 master（`apb_midx`）。",
    # ptp sub-modules
    ("ptp_ingress", "ptp_axis_drop"): "去掉 PTP 封包前面的 Ethernet / IP / UDP header。",
    ("ptp_ingress", "u_axis_buffer"): "PTP 訊息的緩衝，並從 HIF 時脈跨到 PTP 時脈。",
    ("ptp_ingress", "ptp_axis_reg"): "緩衝輸出的暫存級。",
    ("ptp_ingress", "axis_to_ptp"): "把 PTP 訊息收集成一個向量（`o_ptp_ingress_data`），完成時 `o_ptp_ingress_vld` 拉高。",
    ("ptp_dly", "u_ptp_egress_data_cdc"): "把要送出的 PTP 訊息欄位（domain、source port、時間戳等）從 PTP 時脈搬到送出端時脈。",
    ("ptp_calc", "u_moving_avg"): "對 mean path delay 做移動平均，平均長度由 `i_cfg_avg_fact` 設定。",
    ("moving_avg", "dly_buffer"): "存最近 N 筆樣本；新樣本加入總和時，最舊的樣本由這裡讀出並從總和扣除。",
    ("ptp_egress", "req_to_axis"): "把 PTP 訊息向量轉成 AXIS 拍，長度依訊息類型（`o_ptp_tx_len`）而定。",
    # packetizer
    ("packetizer_static", "u_vp"): "每個 VP 一份的 `virtual_port`：寫入路由後的輸出位元，跨到 HIF 時脈輸出。",
    ("virtual_port", "u_in_is_last_sync"): "寫入端寫入 frame 最後一筆時產生脈衝，同步到輸出時脈，讓輸出閘控知道 FIFO 內已有完整 frame 結尾。",
    ("virtual_port", "axis_buffer"): "VP 的雙時脈 FIFO：SIF 時脈寫入、HIF 時脈讀出，並把 `VP_SIZE` 寬度轉成輸出寬度。",
    ("packetizer", "sort_inst"): "每個保留拍（`NUM_CYCLES` 個）一份的排序網路：依設定 RAM 的 `sort_sel` 置換該拍的 `SORT_RESOLUTION` 單位。只在 `SORT_ENABLE = 1` 時存在。",
    ("packetizer", "vp_inst"): "每個 VP 一份的 `virtual_port`：依設定 RAM 的 VP 欄位決定這拍是否寫入，寫入重排後的資料並跨到 HIF 時脈。",
    # dp_pkt family
    ("dp_pkt", "frame_crc_inst"): "並行 CRC 計算：對 payload 每拍更新 CRC，結果（`o_crc`）供 metadata 封包回報 frame CRC。",
    ("dp_pkt_ts", "u_reg_fifo"): "暫存各輸入的 SOF 請求與當時的 PTP 時間。",
    ("dp_pkt_ts", "u_priority_arb"): "多個輸入同時有 SOF 時，依編號優先順序逐一寫入 RAM。",
    ("dp_pkt_ts", "u_dp_ram"): "時間戳 RAM：每個輸入一格，寫入 SOF 時的 PTP 時間；header FSM 以 `i_ptp_sel` 讀出。",
    ("dp_pkt_hdr", "u_axis_reg"): "header 輸出的暫存級。",
})

OVERVIEW.update({
    # ---- top-level blocks ----
    "rx_parser": "每個 host 埠一份，接收從 host（Ethernet MAC）來的封包，解析 header、分類後送到對應的處理路徑。\n\n封包整包先存進緩衝，同時逐欄位解析 Ethernet / VLAN / IPv4 / UDP / RoCE BTH，檢查目的位址、IPv4 checksum 與 FCS。整包收完後依分類送往五個輸出之一：sensor TX（RoCE 寫入）、PTP、bridge、低速控制路徑（ECB、ARP、ping、BOOTP），或丟棄。`ENABLE_ROCE_ACK = 1` 時還會對 RoCE RC 封包回 ACK。",
    "rx_ls_parser": "控制平面（低速，8 位元寬）的封包處理中心，整個 IP 一份，服務所有 host 埠。\n\n收集各 host 埠送來的低速封包，交給四個處理器：ECB 暫存器讀寫、ARP / ping、BOOTP、周邊事件通知。處理器產生的回應統一加上 Ethernet / IPv4 / UDP header 與 ICRC，送回對應的 host 埠。ECB 處理器同時是存取全部暫存器的 APB master。",
    "eth_pkt": "每個 host 埠一份，是封包送進 Ethernet MAC 前的最後一級。\n\n把所有送往這個 host 埠的來源（感測器資料、PTP、RoCE ACK、控制平面回應、PAUSE、bridge）以封包為單位做優先權仲裁，合成一條輸出串流；視設定插入 VLAN tag；MAC 長時間不接收時丟棄資料，並輸出送出封包計數與 PTP 送出通知。",
    "dp_pkt_top": "感測器資料的封包化，整個 IP 一份，服務所有 Virtual Port 與 host 埠。\n\n輪流選出有資料的 Virtual Port，依 config RAM 中該 sensor 的設定（目的 MAC / IP / port、QP、RoCE buffer）決定封包長度與 header，把 payload 切成 RoCEv2（或 1722B CoE）封包；加上 header 與 ICRC 後送往對應的 host 埠。frame 結束時另送 metadata 封包，內含 frame 開始時間戳、CRC 與計數。",
    "ptp_top": "IEEE 1588 / gPTP 的 slave 時鐘，整個 IP 一份。\n\n從 host 收 PTP 訊息（Sync、Follow_Up、Delay_Resp、Pdelay 類），量測與 master 的時間差與路徑延遲，再以數位 PLL 調整本地計時器的頻率；首次同步時直接載入 master 時間。輸出秒、奈秒與 PPS，供時間戳與其他模組使用。Delay_Req / Pdelay_Req 經 `eth_pkt` 送出。",
    "sensor_tx_pkt_proc": "host 往感測器（sensor TX）方向的封包前處理，整個 IP 一份，服務所有 host 埠。\n\n`rx_parser` 送來的 RoCE 寫入封包在這裡去掉 header 與 ICRC，只留 payload；再依 BTH 目的 QP 的 [8:1] 把 payload 送到對應的 sensor TX 通道。",
    "tx_stream_buffer": "每個 sensor TX 一份，把 host 時脈下以封包突發到達的資料，轉成感測器時脈下連續輸出的串流。\n\n資料先寫入雙時脈 FIFO，預填到 almost-full 後才開始輸出；FIFO 到 almost-full 時要求 host 暫停（PAUSE），降到 almost-empty 時解除。另記錄水位與溢位、欠位狀態。",
    "pause_gen": "每個 host 埠一份，在 `tx_stream_buffer` 要求時產生 Ethernet PAUSE 訊框（802.3x），送往 `eth_pkt`。請求持續時，每送出一次就倒數 quanta 對應的時間，數完再送下一次；請求解除（`i_start` 下降）時立即再送一次 PAUSE 以恢復傳輸。",
    "data_gen": "每個 sensor RX 一份的測試資料產生器（定義 `SIF_RX_DATA_GEN` 時存在）。\n\n依暫存器設定產生 PRBS 或遞增資料，可與 PPS 同步開始；暫存器選擇後取代感測器輸入送進 `packetizer_top`，用來在沒有感測器時測試資料路徑。",
    "bridge_pkt_proc": "Bridge 模式（定義 `BRIDGE_IF_INST`）的封包轉送，整個 IP 一份。\n\n此模式下感測器介面被當作額外的 Ethernet 埠：host 埠收到的封包依 `routing_table` 查得的目的地送往感測器介面或其他 host 埠，感測器介面收到的封包送往 host 埠；PTP Delay_Req / Delay_Resp 另有對應處理。",
    "routing_table": "Bridge 模式的 MAC 位址表，整個 IP 一份。\n\n從各感測器介面收到的封包學習來源 MAC（寫入 CAM），`bridge_pkt_proc` 以目的 MAC 查詢時回傳對應的感測器介面；並判斷封包是否為 PTP Delay_Req。",
    "glb_ctrl_top": "全域控制與狀態暫存器，以及 GPIO，整個 IP 一份。控制字輸出全域控制（`hsb_ctrl`）與 GPIO 的輸出值、方向；狀態字提供版本、UUID 與 GPIO 輸入。",
    "eeprom_info": "開機時經 I2C 從板上 EEPROM 讀出板級資訊（MAC 位址、序號、base IP 等）並檢查 CRC，整個 IP 一份（定義 `ENUM_EEPROM` 時存在）。\n\n讀取期間由本模組以 APB master 控制 I2C 控制器；讀完後把 APB 交還給系統，並輸出讀到的資訊與有效旗標。",
    "sys_init": "開機時依初始化表寫入暫存器，整個 IP 一份（定義 `N_INIT_REG` 時存在）。`i_init` 上升後啟動 APB master `m_apb_reg`，依序寫入 `N_INIT_REG` 筆位址 / 資料，完成後 `o_done` 拉高。",
    "reset_gen": "產生 IP 內各時脈域的 reset，整個 IP 一份。系統 reset 與軟體 reset 非同步進入，對 APB、HIF、PTP 與每個 sensor RX / TX 時脈各以一個 `reset_sync` 在該時脈下同步解除。",
    "spi_ctrl_fsm": "SPI 主控制器（定義 `SPI_INST` 時存在）。軟體在資料緩衝寫好一筆交易（命令、寫入、讀取、turnaround 長度）後啟動，本模組把交易拆成一連串 byte 命令交給 `spi` 位元層執行，讀回的資料寫回緩衝；完成時送出事件。",
    "i2c_ctrl_fsm": "I2C 主控制器（定義 `I2C_INST` 時存在）。軟體在資料緩衝寫好一筆交易（裝置位址、寫入 byte 數、讀取 byte 數）後啟動，本模組把交易拆成一連串 byte 命令交給 `i2c` byte 層執行，讀回的資料寫回緩衝；完成時送出事件。",
    "uart_ctrl_fsm": "UART 控制器（定義 `UART_INST` 時存在）。APB 暫存器設定鮑率與格式，送出 / 接收資料經 FIFO 緩衝，`uart` 核心負責位元層收發；錯誤與 FIFO 狀態可產生中斷。",
    # ---- packetizer family ----
    "packetizer": "`PACKETIZER_ENABLE = 1` 時的可程式化資料路徑，位於 `packetizer_top` 內。\n\n保留最近 `NUM_CYCLES` 拍輸入（`din_pipe`），依設定 RAM 每一列的內容：以排序網路置換各拍的位元單位、決定每個輸出區段取哪一拍、決定寫入哪個 VP。設定 RAM 由 APB 寫入，排程 FSM 每拍給出列號。",
    "packetizer_static": "`PACKETIZER_ENABLE = 2` 時的固定 pattern 資料路徑，位於 `packetizer_top` 內。\n\n依 `pack_scratch` 選定的 pattern ID，從合成時產生的 catalog 查出該 pattern 的排程（列數、每列是否讀新輸入、latency）與逐位元路由；每個輸出位元固定取自最近幾拍輸入中的某一位元。不支援的 ID 走 bypass。",
    "virtual_port": "Virtual Port（VP）：把資料路徑的輸出累積成 `VP_SIZE` 單位寫入雙時脈 FIFO，從感測器時脈跨到 host 時脈輸出。\n\n寫入方式由 `DYNAMIC_VP` 決定（固定大小或可變長度累積）。輸出端在 FIFO 內有完整 frame 結尾或資料足夠時才放行，並回報 almost-full / empty 給上游做背壓。",
    "odd_even_gen": "Batcher odd-even merge 排序網路，在 `packetizer` 中當作可程式化的置換網路：依每級的選擇訊號交換相鄰元素，把 `SORT_RESOLUTION` 位元的單位重新排列。每 `PIPE_DEPTH` 級插一級暫存器。",
    # ---- dp_pkt family ----
    "dp_pkt": "每個 host 埠一份的 payload 切割器，位於 `dp_pkt_top` 內。\n\n header FSM 決定好要送哪個輸入、送多長後，從該輸入讀出這個長度的資料作為封包 payload，產生 tlast；同時接續計算該輸入整個 frame 的 CRC，並追蹤輸入是否失去 frame 同步。",
    "dp_pkt_hdr": "封包 header 的產生器，位於 `dp_pkt_top` 內。依 header 類型（RoCE、CoE 等）選擇 header 內容與長度，在 payload 之前以 AXIS 送出；送出期間 `o_busy` 為 1。",
    "dp_pkt_ts": "frame 開始時間戳的收集，位於 `dp_pkt_top` 內。各輸入的 SOF 到來時記下當時的 PTP 時間，依優先權逐一寫入時間戳 RAM；header FSM 以輸入編號讀出，放進 metadata 封包。",
    # ---- rx_ls_parser family ----
    "arp_ping_pkt_proc": "回應 ARP 請求與 ICMP echo（ping），位於 `rx_ls_parser` 內。收到目的位址為本機的請求時，改寫 header（交換來源 / 目的位址、改 opcode / type）後把封包原路送回，來源 MAC 為本機 MAC。",
    "bootp": "BOOTP 用戶端，位於 `rx_ls_parser` 內。開機後週期性送出 BOOTP request 宣告本機（vendor 欄位含板級資訊、版本、狀態與 PTP 時間），收到 reply 時取得 IP 位址並輸出。",
    "ecb_rdwr_ctrl": "ECB（Ethernet Control Bus）命令處理器，位於 `rx_ls_parser` 內。host 以 UDP（或 RoCE WRITE）封包送來一串「APB 位址 + 資料」，本模組逐筆以 APB master 執行讀寫，再回一個帶狀態與讀回資料的回應封包。",
    "ctrl_bus_evt_int": "周邊事件通知，位於 `rx_ls_parser` 內。周邊（I2C、SPI 等）的事件依暫存器致能觸發：先由 `ctrl_bus_evt_fsm` 執行事先設定的 APB 操作，再把事件內容組成通知封包送往 host。",
    "ctrl_bus_evt_fsm": "事件觸發的 APB 指令序列器，位於 `ctrl_bus_evt_int` 內。事件發生時依優先權選出一個事件，從 config RAM 讀出該事件對應的一段 APB 讀寫程式依序執行；逾時或錯誤時回報。",
    "roce_ack": "RoCE RC 接收端的 ACK / NAK 產生器，位於 `rx_parser` 內（`ENABLE_ROCE_ACK = 1` 時存在）。依收到封包的 BTH（QP、PSN、opcode）與 QP RAM 中的期望 PSN 判斷是否正確，產生 ACK 或 NAK 封包並附加 ICRC。",
    # ---- ptp family ----
    "ptp_ingress": "PTP 收進路徑，位於 `ptp_top` 內。去掉 PTP 封包的 Ethernet / IP / UDP header，把 PTP 訊息從 HIF 時脈搬到 PTP 時脈，收集成一個向量並按 byte 拆開給 `ptp_parser`。",
    "ptp_parser": "解析 PTP 訊息，位於 `ptp_top` 內。依 messageType 分出 Sync、Follow_Up、Delay_Resp、Pdelay 類訊息，取出時間戳、correctionField、sequenceId 與 source port，檢查 domain 與 profile 後送給 `ptp_sync` / `ptp_dly`。",
    "ptp_sync": "處理 Sync / Follow_Up，位於 `ptp_top` 內。記下本地接收時間 t2 與 master 送出時間 t1（one-step 取自 Sync、two-step 取自 Follow_Up），首次同步時要求 `ptp_timer` 直接載入時間；E2E 模式下觸發 Delay_Req。",
    "ptp_dly": "路徑延遲量測，位於 `ptp_top` 內。產生 Delay_Req（E2E）或 Pdelay_Req（P2P / gPTP，每個 PPS 一次）訊息，記錄送出與收到回應的時間戳，交給 `ptp_calc`。",
    "ptp_calc": "PTP 的 offset 與路徑延遲計算，位於 `ptp_top` 內。由 Sync 與延遲量測的時間戳（扣除 correctionField 與非對稱延遲）算出 mean path delay（經移動平均）與 offset from master，輸出給 `dpll`。",
    "dpll": "數位 PLL 的迴路濾波器（PI 控制器），位於 `ptp_top` 內。以 offset from master 為相位誤差，比例與積分兩條路徑相加得到頻率調整值 `fa_adj`，送給 `ptp_timer`。",
    "ptp_timer": "PTP 本地時鐘，位於 `ptp_top` 內。`{sec, nano_sec}` 加上小數奈秒，每拍加上標稱增量與 DPLL 的頻率調整；收到載入要求時直接設為 master 時間；輸出 PPS。",
    "ptp_egress": "PTP 送出路徑，位於 `ptp_top` 內。把 `ptp_dly` 給的 PTP 訊息向量依訊息長度轉成 AXIS 封包輸出。",
    # ---- lib ----
    "apb_intc_top": "APB 互連，整個 IP 一份。把各 APB master（ECB、`sys_init`、`eeprom_info`、事件序列器）的存取依位址分層解碼到所有模組的暫存器：第一層分大區塊，第二層再分到各 host 埠、sensor RX / TX、周邊與 RoCE。另有逾時看門狗：slave 太久沒回應時回錯誤。",
    "apb_switch": "APB 位址解碼與多工：多個 master 時先以 `rrarb` 選出一個，再依位址選出一個 slave，把請求送過去、把該 slave 的回應送回；逾時時回應錯誤與固定值。",
    "apb_ff": "APB 請求的一級暫存：`psel`、`penable`、`paddr`、`pwdata`、`pwrite` 晚一拍送出，用來切斷 APB 匯流排上的長路徑。",
    "s_apb_reg": "APB slave 暫存器組：`N_CTRL` 個控制字（APB 可讀寫）與 `N_STAT` 個狀態字（唯讀），幾乎每個模組都用它當暫存器。依 APB 與使用端時脈的關係（同一時脈、同源、不同源）選擇直接連線、打一拍或 `reg_cdc` 跨時脈。",
    "s_apb_ram": "APB 可讀寫的 RAM，同時給使用端讀寫（config RAM、QP RAM 等）。APB 端的讀寫請求同步到使用端時脈執行，完成後同步回 APB 時脈產生 `pready`。",
    "m_apb_reg": "APB master 序列器：啟動後依序對 `N_REG` 筆位址發出 APB 讀寫，資料取自輸入陣列；`sys_init` 用它寫入初始暫存器。",
    "axis_buffer": "通用的 AXIS 封包緩衝：輸入端寬度轉換 → FIFO（單時脈或雙時脈）→ 輸出暫存 → 輸出端寬度轉換。可選擇存滿整包才送（`WAIT2SEND`）、封包間延遲（`LATENCY_CNT`）、無背壓模式。",
    "axis_buffer_tx": "TX 方向的封包緩衝（`tx_stream_buffer` 使用），結構與 `axis_buffer` 類似：寬度轉換 → FIFO → 暫存 → 寬度轉換，並輸出 FIFO 水位給上層做預填與 PAUSE 判斷。",
    "axis_reg": "一級 AXIS 暫存（register slice），可選擇有無 skid buffer：有 skid 時 `tready` 也被暫存，切斷前後兩級的組合路徑。",
    "axis_arb": "AXIS 封包仲裁器：多路輸入以封包為單位仲裁成一路輸出，並帶出來源索引。仲裁方式由 `ARB_TYPE` 選擇輪流或優先權；每一路可選擇加輸入暫存。",
    "rrarb": "輪流（round-robin）仲裁器：上一拍的持有者請求還在就繼續授權給它（`idle` 為 1 時才換人），否則從上次授權者的下一個開始找第一個有請求者。",
    "priority_arb": "優先權仲裁器：與 `rrarb` 相同的鎖定規則，換人時選編號最小的請求者。",
    "axis_drop": "去掉每個封包開頭 `DROP_WIDTH` 位元（例如 header），其餘資料往前對齊後輸出；`tuser` 可跟著資料走。",
    "axis_drop_tail": "去掉每個封包最後 `DROP_WIDTH` 位元（例如 FCS、ICRC）：資料延遲幾拍，看到 `tlast` 時就能決定尾端位置，修正最後一拍的 `tkeep` 與 `tlast`。",
    "axis_insert": "在封包固定位置（`BIT_OFFSET`）插入一段資料（例如 VLAN tag），之後的資料往後錯位；只對 `i_insert` 為 1 的封包作用。",
    "axis_remove": "從封包固定位置（`BIT_OFFSET`）移除一段資料（例如 VLAN tag），之後的資料往前對齊；被移除的內容另外輸出。",
    "axis_hdr": "在封包 payload 前面加上 header：第一拍時鎖存 header，依 header 與資料寬度的關係把 header 與 payload 拼接成連續的資料拍。",
    "axis_ftr": "在封包尾端附加 footer（例如 ICRC）：依最後一拍已用的 byte 數決定 footer 接在哪裡，必要時多出一拍。",
    "axis_mask": "對封包開頭前 `MASK_CYCLES` 拍的資料套用遮罩（OR / AND / XOR），用於 ICRC 計算時把不參與的欄位設為固定值。",
    "axis_gearbox": "AXIS 寬度轉換：輸入寬度小於輸出時累積多拍成一拍，大於時把一拍拆成多拍，相等時直接連線。",
    "axis_to_vec": "把一個 AXIS 封包（或其開頭）收集成一個寬向量，完成時輸出 `o_valid` 與 byte 數；常用來取出 header 欄位。",
    "vec_to_axis": "把一個固定長度的向量轉成 AXIS 封包：`trigger` 上升沿啟動，資料佔若干拍，必要時補 padding 到最小長度。",
    "vec_to_axis_dyn_len": "`vec_to_axis` 的可變長度版本：啟動時鎖存資料與 byte 長度，依長度決定送幾拍與最後一拍的 `tkeep`。",
    "axis_checker": "AXIS 協定檢查（只用於驗證）：以 assertion 檢查 valid 穩定性、封包中間 tkeep、封包最小 / 最大長度等。",
    "sc_fifo": "單時脈 FIFO：讀寫同一時脈，提供 full / empty、almost-full / almost-empty、筆數與溢位、欠位旗標；記憶體樣式依 `MEM_STYLE` 與深度選擇。",
    "dc_fifo_stub": "雙時脈 FIFO 的轉接層：把參數與埠直接轉給 `dc_fifo_generic`。",
    "dc_fifo_generic": "雙時脈 FIFO：讀寫指標以 Gray code 在兩個時脈之間同步，各自判斷 full / empty 與 almost 旗標；`RST_SYNC = \"TRUE\"` 時兩端 reset 先握手完成才開始運作。",
    "reg_fifo": "以暫存器實作的小型 FIFO（深度小），用於排隊少量請求或結果。",
    "dp_ram": "雙埠 RAM 的行為模型：依 `MEM_STYLE` 選分散式或 block RAM，依 `RAM_TYPE` 選真雙埠（兩埠都可寫）或簡單雙埠（A 寫 B 讀）。",
    "cam": "小型 CAM（內容定址記憶體）：以 key 查詢時並行比對所有有效項目，命中時給出項目編號與內容；`routing_table` 用來存 MAC 位址。",
    "data_sync": "多級同步器：每個位元一條 `SYNC_DEPTH` 級的移位暫存器，帶合成屬性讓工具把它們放在一起、不做最佳化，用於單一位元或 Gray code 跨時脈。",
    "pulse_sync": "單拍脈衝跨時脈：來源端每個脈衝把一個電位翻轉，翻轉後的電位經同步器送到目的端，目的端偵測變化還原成單拍脈衝。",
    "reg_cdc": "多位元值的跨時脈：四相握手，來源端鎖存值並送出請求，目的端收到請求後取值並回確認，一次傳一個完整的值。",
    "streaming_cdc": "持續變化的多位元值（例如 PTP 時間）的跨時脈：來源端把值寫入雙時脈 FIFO，目的端連續讀出；來源較快時以相位累加器限制寫入速率。",
    "cdc_reset_handshake": "確認跨時脈的兩端都已離開 reset：雙方互送就緒與確認，完成後才讓 FIFO 或脈衝同步器開始運作。",
    "reset_sync": "reset 同步器：非同步拉入 reset、同步解除；軟體 reset 或 PLL 未鎖定時也維持 reset。",
    "edge_to_pulse": "偵測輸入的上升沿，輸出單拍脈衝。",
    "lfsr_hc": "並行 CRC / LFSR 計算：每拍處理 `DATA_WIDTH` 位元，依目前狀態與輸入資料以展開的 XOR 方程式算出下一個狀態。",
    "prbs_lfsr_hc": "並行 PRBS 產生器：每拍依目前狀態以展開的 XOR 方程式產生 `DATA_WIDTH` 位元的偽隨機序列。",
    "moving_avg": "2^N 點滑動平均（N 由設定決定）：新樣本加入累加和，最舊的樣本從延遲 FIFO 取出並扣除，輸出累加和右移 N 位。",
    "roce_icrc": "RoCEv2 ICRC 的計算與附加：封包複製一份去掉 Ethernet header、遮蔽規定的欄位後計算 CRC-32，原封包讀到尾端時把 ICRC 附加上去。",
    "spi": "SPI 位元層引擎：一次處理一個 byte 命令，依除頻值產生 SCLK 與 CS，移出寫入資料、移入讀取資料，完成時回 `cmd_ack`。",
    "i2c": "I2C byte 層控制器：一次處理一個 byte，產生 START / STOP、逐位元收送資料與 ACK，以 open-drain 致能驅動 SCL / SDA，並支援 clock stretching。",
    "uart": "UART 位元層：依鮑率除數收送起始位元、資料、同位與停止位元，偵測 frame / 同位錯誤與雜訊，支援 CTS / RTS 流量控制。",
})
