# `eeprom_info`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`eeprom_info`](README.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`eeprom_info`](README.md)。

## 概要

開機時透過 I2C 從板上 EEPROM 讀出板資訊。讀取期間（`state != SEQ_DONE`）APB 主端由本模組的 `eth_apb_m2s` 控制，讀完才交還給系統（`sys_apb_m2s`）。每次 APB 讀回成功（`penable && pready`）時，依目前讀到的 EEPROM byte 位置 `byte_cntr` 把資料（小端序，逐 byte 反轉）放進對應欄位：0x14–0x27 是 `board_version`（20 byte），0x3C 是 `ip_addr`，0x40 的值等於 0x17 時 `ip_addr_vld` 才成立，0x44–0x49 是 `mac_addr`，0x4A–0x50 是 `board_sn`。未讀到前各欄位用 reset 預設值（例如 MAC `CA:FE:C0:FF:EE:00`）。`eeprom_crc_err` 在 EEPROM 內容的 CRC 檢查不為 0 時成立。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| → | `其他（輸出埠）` | `board_sn`、`board_version`、`eeprom_crc_err`、`ip_addr`、`ip_addr_vld`、`mac_addr` |
| → | `APB（輸出埠）` | `o_apb_m2s` |

### 原始碼

**宣告**

```systemverilog
L60   logic [W_DATA-1:0] eth_data;
L61   logic [W_ADDR-1:0] eth_addr;
L62   logic              eth_wren;
L72   logic [3:0]                     reg_seq;
L73   logic [$clog2(FIVE_MS_CNT)-1:0] wait_cntr;
L74   logic [7:0]                     byte_cntr;
L75   logic [31:0]                    read_data;
L76   logic [7:0]                     eeprom_crc;
L77   logic [31:0]                    reg_addr;
L79   logic                           psel;
L80   logic                           penable;
L81   logic              [W_ADDR-1:0] paddr;
L82   logic              [W_ADDR-1:0] pwdata;
L83   logic                           pwrite;
L84   logic                           pserr;
L86   logic              [7:0]        init_delay;
L87   logic                           init_en;
L287    logic [7:0] odd;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv)）

```systemverilog
L67   assign sys_apb_m2s = 0;

L89   always_ff @(posedge i_aclk) begin
L90     if (i_arst) begin
L91       init_delay <= 32;
L92       init_en    <= 1'b0;
L93     end
L94     else begin
L95       if (i_init) begin
L96         init_delay <= (|init_delay) ? init_delay - 1'b1 : init_delay;
L97         init_en    <= (init_delay == 1);
L98       end
L99       else begin
L100        init_delay <= 32;
L101        init_en    <= 1'b0;
L102      end
L103    end
L104  end

L106  assign eeprom_dval = (state == SEQ_DONE) | ((init_delay == 1) & !i_init);

L108  always_comb begin
L109    if (NUM_WR_BYTE_RD == 16'd2) begin
L110      reg_addr = {16'h0000, byte_cntr[7:0], 8'h00};
L111    end
L112    else begin
L113      reg_addr = {24'h0000_00, byte_cntr[7:0]};
L114    end
L115  end

L121  assign eth_addr = (reg_seq == 4'h0) ? 32'h0300_0200 :  // Clear Start
L122                    (reg_seq == 4'h1) ? 32'h0300_020C :
L123                    (reg_seq == 4'h2) ? 32'h0300_0208 :
L124                    (reg_seq == 4'h3) ? 32'h0300_0210 : // Timeout
L125                    (reg_seq == 4'h4) ? 32'h0300_0300 :
L126                    (reg_seq == 4'h5) ? 32'h0300_0200 :
L127                    (reg_seq == 4'h6) ? 32'h0300_0280 : //Status
L128                    (reg_seq == 4'h7) ? 32'h0300_0300 :
L129                    (reg_seq == 4'h8) ? 32'h0300_0304 :
L130                    (reg_seq == 4'h9) ? 32'h0300_0308 :
L131                    (reg_seq == 4'hA) ? 32'h0300_030C :
L132                    (reg_seq == 4'hB) ? 32'h0300_0310 :
L133                    (reg_seq == 4'hC) ? 32'h0300_0314 :
L134                    (reg_seq == 4'hD) ? 32'h0300_0318 :
L135                                        32'h0300_031C ;

L137  assign eth_data = (reg_seq == 4'h0) ? {32'h0000_0000} :                // clear Start
L138                    (reg_seq == 4'h1) ? {32'h0000_00, CLK_DIV_CNT} :     // clk_cnt
L139                    (reg_seq == 4'h2) ? {16'h0020, NUM_WR_BYTE_RD} :     // {num_rd_bytes, num_wr_bytes} read 28 bytes
L140                    (reg_seq == 4'h3) ? {32'h004C4B40} :                 // Timeout
L141                    (reg_seq == 4'h4) ? reg_addr :                       // EEPROM Read from address (Gigabit Ethernet MAC byte 0)
L142                    (reg_seq == 4'h5) ? 32'h0050_0001 :                  // Write CONTROL with device addr and start
L143                                        32'h0000_0000;                   // Read STATUS[0] Busy

L145  assign eth_wren = (reg_seq == 4'h0) ? 1'b1 :  // clk_cnt
L146                    (reg_seq == 4'h1) ? 1'b1 :  // clk_cnt
L147                    (reg_seq == 4'h2) ? 1'b1 :  // {num_rd_bytes, num_wr_bytes} read 28 bytes
L148                    (reg_seq == 4'h3) ? 1'b1 :  // EEPROM Read from address (Gigabit Ethernet MAC byte 0)
L149                    (reg_seq == 4'h4) ? 1'b1 :  // Timeout
L150                    (reg_seq == 4'h5) ? 1'b1 :  // Write CONTROL with device addr and start
L151                                        1'b0;   // Read STATUS[0] Busy

L154  always_ff @(posedge i_aclk) begin
L155    if (i_arst) begin
L156  
L157      state     <= IDLE;
L158      reg_seq   <= 0;
L159      wait_cntr <= 0;
L160      byte_cntr <= 0;
L161  
L162      psel      <= 0;
L163      penable   <= 0;
L164      paddr     <= 0;
L165      pwdata    <= 0;
L166      pwrite    <= 0;
L167      pserr     <= 0;
L168  
L169    end
L170    else begin
L171  
L172      pserr    <= i_apb_s2m.pserr & i_apb_s2m.pready;
L173  
L174      case (state)
L175  
L176        IDLE: begin
L177          reg_seq   <= 0;
L178          wait_cntr <= 0;
L179          byte_cntr <= 0;
L180          psel      <= 0;
L181          penable   <= 0;
L182          pwrite    <= 0;
L183          paddr     <= 0;
L184          pwdata    <= 0;
L185          if (init_en) begin
L186            state  <= SEQ_START;
L187            psel   <= 1;
L188            pwrite <= eth_wren;
L189            paddr  <= eth_addr;
L190            pwdata <= eth_data;
L191          end
L192        end
L193  
L194        SEQ_START: begin
L195          penable   <= 1 ^ i_apb_s2m.pready;
L196          if (penable & i_apb_s2m.pready) begin
L197            psel      <= 0;
L198            penable   <= 0;
L199            pwrite    <= 0;
L200            paddr     <= 0;
L201            pwdata    <= 0;
L202            wait_cntr <= 32;
L203            if (reg_seq == 4'h0 && byte_cntr[7:0] == 8'b11111111) begin
L204              state   <= SEQ_DONE;
L205            end
L206            else if (reg_seq == 4'd6 && i_apb_s2m.prdata[0] == 1) begin
L207              state   <= SEQ_WAIT;
L208            end
L209            else if (reg_seq > 4'h6) begin
L210              state   <= SEQ_BYTES;
L211              reg_seq <= reg_seq + 1'b1;
L212            end
L213            else begin
L214              state   <= SEQ_WAIT;
L215              reg_seq <= reg_seq + 1'b1;
L216            end
L217          end
L218        end
L219  
L220        SEQ_BYTES: begin
L221          byte_cntr <= byte_cntr + 1'b1;
L222  
L223          if (byte_cntr[7:0] == 8'b11111111) begin
L224            byte_cntr <= byte_cntr;
L225            state     <= SEQ_WAIT;
L226          end
L227          else if (byte_cntr[1:0] == 2'b11) begin
L228            state <= SEQ_WAIT;
L229          end
L230          if (reg_seq == 4'hF) begin
L231            reg_seq <= 4'h0;
L232          end
L233        end
L234  
L235        SEQ_WAIT: begin
L236          if (|wait_cntr) begin
L237            wait_cntr    <= wait_cntr - 1'b1;
L238          end
L239          if (~|wait_cntr) begin
L240            state   <= SEQ_START;
L241            psel    <= 1'b1;
L242            pwrite  <= eth_wren;
L243            paddr   <= eth_addr;
L244            pwdata  <= eth_data;
L245          end
L246        end
L247  
L248        SEQ_DONE: begin
L249          state          <= SEQ_DONE;
L250        end
L251  
L252        default: state <= IDLE;
L253  
L254      endcase
L255    end
L256  end

L258  assign eth_apb_m2s.psel    = psel;

L259  assign eth_apb_m2s.penable = penable;

L260  assign eth_apb_m2s.paddr   = paddr;

L261  assign eth_apb_m2s.pwdata  = pwdata;

L262  assign eth_apb_m2s.pwrite  = pwrite;

L264  assign o_apb_m2s = (state != SEQ_DONE) ? eth_apb_m2s : sys_apb_m2s;

L266  always_ff @(posedge i_aclk) begin
L267    if (i_arst) begin
L268      read_data <= 32'h00000000;
L269    end
L270    else if (penable & i_apb_s2m.pready) begin
L271      read_data <= i_apb_s2m.prdata[31:0];
L272    end
L273  end

L301  always_ff @(posedge i_aclk) begin
L302    if (i_arst) begin
L303      eeprom_crc <= 8'h00;
L304    end
L305    else if ((state == SEQ_BYTES) && (byte_cntr[1:0] == 2'b00)) begin
L306      eeprom_crc <= nextCRC(read_data[7:0], eeprom_crc);
L307    end
L308    else if ((state == SEQ_BYTES) && (byte_cntr[1:0] == 2'b01)) begin
L309      eeprom_crc <= nextCRC(read_data[15:8], eeprom_crc);
L310    end
L311    else if ((state == SEQ_BYTES) && (byte_cntr[1:0] == 2'b10)) begin
L312      eeprom_crc <= nextCRC(read_data[23:16], eeprom_crc);
L313    end
L314    else if ((state == SEQ_BYTES) && (byte_cntr[1:0] == 2'b11)) begin
L315      //Don't include last byte in CRC calc
L316      if (!(byte_cntr[7:2]==6'b111111)) begin
L317        eeprom_crc <= nextCRC(read_data[31:24], eeprom_crc);
L318      end
L319    end
L320  end

L322  assign eeprom_crc_err = (|eeprom_crc);

L328  always_ff @(posedge i_aclk) begin
L329    if (i_arst) begin
L330      board_version <= 160'h00000000_00000000_00000000_00000000_00000000;
L331    end
L332    else if ((byte_cntr[7:5] == 3'h0) && (byte_cntr[4:2] == 3'h5) && penable && i_apb_s2m.pready) begin
L333      board_version[159:152] <= i_apb_s2m.prdata[7:0];
L334      board_version[151:144] <= i_apb_s2m.prdata[15:8];
L335      board_version[143:136] <= i_apb_s2m.prdata[23:16];
L336      board_version[135:128] <= i_apb_s2m.prdata[31:24];
L337    end
L338    else if ((byte_cntr[7:5] == 3'h0) && (byte_cntr[4:2] == 3'h6) && penable && i_apb_s2m.pready) begin
L339      board_version[127:120] <= i_apb_s2m.prdata[7:0];
L340      board_version[119:112] <= i_apb_s2m.prdata[15:8];
L341      board_version[111:104] <= i_apb_s2m.prdata[23:16];
L342      board_version[103:96]  <= i_apb_s2m.prdata[31:24];
L343    end
L344    else if ((byte_cntr[7:5] == 3'h0) && (byte_cntr[4:2] == 3'h7) && penable && i_apb_s2m.pready) begin
L345      board_version[95:88]   <= i_apb_s2m.prdata[7:0];
L346      board_version[87:80]   <= i_apb_s2m.prdata[15:8];
L347      board_version[79:72]   <= i_apb_s2m.prdata[23:16];
L348      board_version[71:64]   <= i_apb_s2m.prdata[31:24];
L349    end
L350    else if ((byte_cntr[7:5] == 3'h1) && (byte_cntr[4:2] == 3'h0) && penable && i_apb_s2m.pready) begin
L351      board_version[63:56]   <= i_apb_s2m.prdata[7:0];
L352      board_version[55:48]   <= i_apb_s2m.prdata[15:8];
L353      board_version[47:40]   <= i_apb_s2m.prdata[23:16];
L354      board_version[39:32]   <= i_apb_s2m.prdata[31:24];
L355    end
L356    else if ((byte_cntr[7:5] == 3'h1) && (byte_cntr[4:2] == 3'h1) && penable && i_apb_s2m.pready) begin
L357      board_version[31:24]   <= i_apb_s2m.prdata[7:0];
L358      board_version[23:16]   <= i_apb_s2m.prdata[15:8];
L359      board_version[15:8]    <= i_apb_s2m.prdata[23:16];
L360      board_version[7:0]     <= i_apb_s2m.prdata[31:24];
L361    end
L362  end

L368  always_ff @(posedge i_aclk) begin
L369    if (i_arst) begin
L370      ip_addr     <= 32'h00000000;
L371      ip_addr_vld <= 1'b0;
L372    end
L373    else if ((byte_cntr[7:5] == 3'h1) && (byte_cntr[4:2] == 3'h7) && penable && i_apb_s2m.pready) begin
L374      ip_addr[31:24] <= i_apb_s2m.prdata[7:0];
L375      ip_addr[23:16] <= i_apb_s2m.prdata[15:8];
L376      ip_addr[15:8]  <= i_apb_s2m.prdata[23:16];
L377      ip_addr[7:0]   <= i_apb_s2m.prdata[31:24];
L378    end
L379    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h0) && penable && i_apb_s2m.pready) begin
L380      ip_addr_vld <= i_apb_s2m.prdata[7:0] == 8'h17;
L381    end
L382  end

L388  always_ff @(posedge i_aclk) begin
L389    if (i_arst) begin
L390      mac_addr <= 48'hCAFEC0FFEE00;
L391    end
L392    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h1) && penable && i_apb_s2m.pready) begin
L393      mac_addr[47:40] <= i_apb_s2m.prdata[7:0];
L394      mac_addr[39:32] <= i_apb_s2m.prdata[15:8];
L395      mac_addr[31:24] <= i_apb_s2m.prdata[23:16];
L396      mac_addr[23:16] <= i_apb_s2m.prdata[31:24];
L397    end
L398    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h2) && penable && i_apb_s2m.pready) begin
L399      mac_addr[15:8] <= i_apb_s2m.prdata[7:0];
L400      mac_addr[7:0]  <= i_apb_s2m.prdata[15:8];
L401    end
L402  end

L408  always_ff @(posedge i_aclk) begin
L409    if (i_arst) begin
L410      board_sn <= 56'h563412_78563412;
L411    end
L412    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h2) && penable && i_apb_s2m.pready) begin
L413      board_sn[55:48] <= i_apb_s2m.prdata[23:16];
L414      board_sn[47:40] <= i_apb_s2m.prdata[31:24];
L415    end
L416    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h3) && penable && i_apb_s2m.pready) begin
L417      board_sn[39:32] <= i_apb_s2m.prdata[7:0];
L418      board_sn[31:24] <= i_apb_s2m.prdata[15:8];
L419      board_sn[23:16] <= i_apb_s2m.prdata[23:16];
L420      board_sn[15:8]  <= i_apb_s2m.prdata[31:24];
L421    end
L422    else if ((byte_cntr[7:5] == 3'h2) && (byte_cntr[4:2] == 3'h4) && penable && i_apb_s2m.pready) begin
L423      board_sn[7:0] <= i_apb_s2m.prdata[7:0];
L424    end
L425  end
```

行號連結：[L67](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L67-L67)、[L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L89-L104)、[L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L106-L106)、[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L108-L115)、[L121](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L121-L135)、[L137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L137-L143)、[L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L145-L151)、[L154](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L154-L256)、[L258](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L258-L258)、[L259](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L259-L259)、[L260](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L260-L260)、[L261](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L261-L261)、[L262](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L262-L262)、[L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L264-L264)、[L266](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L266-L273)、[L301](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L301-L320)、[L322](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L322-L322)、[L328](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L328-L362)、[L368](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L368-L382)、[L388](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L388-L402)、[L408](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/sys_init/eeprom_info.sv#L408-L425)

</details>
