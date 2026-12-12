// Scoreboard UART: mô hình tham chiếu chu kỳ theo đặc tả, độc lập với RTL
// (port từ duts/uart/dut.py: class Ref, check()).
class uart_ref;
  localparam int I_ = 0, ST = 1, DA = 2, PA = 3, SP = 4;
  int cfg = 3; int txq[$]; int rxq[$];
  int ts = I_, tl = 1, tcnt = 0, tbit = 0, tsh = 0, tfull = 0;
  int rs = I_, rcnt = 0, rbit = 0, rsh = 0, rpok = 1, rprev = 1;
  int perr = 0, ferr = 0, brk = 0, ovr = 0, cerr = 0;

  static function int par(int x); return $countones(x[7:0]) & 1; endfunction

  function void step(int cw, int ci, int tw, int td, int rd, int rl, int clr);
    int D = 2 << (cfg & 3); int NB = ((cfg >> 5) & 1) ? 7 : 8;
    int p = (cfg >> 2) & 3; bit pen = p == 1 || p == 2; int stop2 = (cfg >> 4) & 1;
    bit busy = ts != I_ || rs != I_ || txq.size() > 0;
    int ncfg = cfg, ncerr = cerr;
    bit txfull0 = txq.size() == 4, rxfull0 = rxq.size() == 4, rxv0 = rxq.size() > 0;
    bit popped = 0; int push = -1;
    if (cw) begin if (!busy) ncfg = ci; else ncerr = 1; end
    // TX
    case (ts)
      I_: begin
        tl = 1;
        if (txq.size() > 0) begin
          popped = 1; tsh = txq[0]; tfull = txq[0] & (NB == 7 ? 'h7f : 'hff); ts = ST; tcnt = D - 1; tl = 0;
        end
      end
      ST: if (tcnt == 0) begin ts = DA; tbit = 0; tcnt = D - 1; tl = tsh & 1; tsh >>= 1; end else tcnt--;
      DA: if (tcnt == 0) begin
            tcnt = D - 1;
            if (tbit == NB - 1) begin
              if (pen) begin ts = PA; tl = p == 1 ? par(tfull) : 1 - par(tfull); end
              else begin ts = SP; tl = 1; tbit = 0; end
            end else begin tbit++; tl = tsh & 1; tsh >>= 1; end
          end else tcnt--;
      PA: if (tcnt == 0) begin ts = SP; tl = 1; tcnt = D - 1; tbit = 0; end else tcnt--;
      SP: if (tcnt == 0) begin
            if (stop2 && tbit == 0) begin tbit = 1; tcnt = D - 1; end else ts = I_;
          end else tcnt--;
      default: ;
    endcase
    if (popped) void'(txq.pop_front());
    if (tw && !txfull0) txq.push_back(td);
    // RX
    case (rs)
      I_: if (rprev && !rl) begin rs = ST; rcnt = D / 2 - 1; end
      ST: if (rcnt == 0) begin
            if (rl) rs = I_; else begin rs = DA; rcnt = D - 1; rbit = 0; rsh = 0; end
          end else rcnt--;
      DA: if (rcnt == 0) begin
            rcnt = D - 1; rsh = (rl << 7) | (rsh >> 1);
            if (rbit == NB - 1) begin rs = pen ? PA : SP; rbit = 0; end else rbit++;
          end else rcnt--;
      PA: if (rcnt == 0) begin
            int e = p == 1 ? par(rsh) : 1 - par(rsh);
            rpok = rl == e; rs = SP; rcnt = D - 1;
          end else rcnt--;
      SP: if (rcnt == 0) begin
            if (stop2 && rbit == 0 && rl) begin rbit = 1; rcnt = D - 1; end
            else begin
              int al = NB == 7 ? (rsh >> 1) : rsh;
              rs = I_;
              if (!rl) begin ferr = 1; if (al == 0) brk = 1; end
              if (pen && !rpok) perr = 1;
              if (rxfull0) ovr = 1; else push = al;
              rpok = 1;
            end
          end else rcnt--;
      default: ;
    endcase
    if (rd && rxv0) void'(rxq.pop_front());
    if (push >= 0) rxq.push_back(push);
    if (clr) begin perr = 0; ferr = 0; brk = 0; ovr = 0; ncerr = 0; end
    cfg = ncfg; cerr = ncerr; rprev = rl;
  endfunction
endclass

class uart_sb extends m19_sb_base;
  `uvm_component_utils(uart_sb)
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function int ref_check();
    uart_ref r = new();
    for (int c = 0; c <= n; c++) begin
      bit [31:0] g = o0[c];
      if (g[0] != r.tl || g[1] != (r.txq.size() == 4) || g[2] != (r.txq.size() == 0) ||
          g[3] != (r.rxq.size() > 0) || (r.rxq.size() > 0 && g[11:4] != r.rxq[0]) ||
          g[12] != (r.rxq.size() == 4) || g[13] != r.perr || g[14] != r.ferr || g[15] != r.brk ||
          g[16] != r.ovr || g[17] != r.cerr || o1[c][5:0] != r.cfg) return c;
      if (c == n) break;
      begin
        bit [31:0] v = vin[c];
        r.step(v[0], v[6:1], v[7], v[15:8], v[16], v[17], v[18]);
      end
    end
    return -1;
  endfunction
endclass
