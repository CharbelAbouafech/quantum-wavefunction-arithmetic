`timescale 1ns/1ps
// Fixed-point complex multiplier: (a + jb)(c + jd) = re + j im.
//
//   a, b : wavefunction, W bits with W - 2 fractional bits
//   c, d : phase factor, WC bits with FC = WC - 2 fractional bits
//   re, im : W bits, same format as a and b
//
// DESIGN = 4:  re = ac - bd,  im = ad + bc              (4 multipliers)
// DESIGN = 3:  k1 = c(a + b), k2 = a(d - c), k3 = b(c + d)
//              re = k1 - k3,  im = k1 + k2              (3 multipliers)
//
// All product and sum bits are kept; each output is then rounded once and
// checked for overflow once. This is the same order as the Python model
// (qsim/arithmetic.py), so the two match bit for bit.
module complex_mult #(
    parameter W = 18, parameter WC = 18,
    parameter DESIGN = 4, parameter ROUND = 2, parameter SAT = 1
) (
    input  wire signed [W-1:0]  a, b,
    input  wire signed [WC-1:0] c, d,
    output wire signed [W-1:0]  re, im
);
    localparam FC = WC - 2;
    localparam N  = W + WC + 2;                  // wide enough for every sum

    wire signed [N-1:0] re_full, im_full;

    generate
        if (DESIGN == 4) begin : four
            wire signed [W+WC-1:0] ac, bd, ad, bc;
            booth_wallace_mult #(.WA(W), .WB(WC)) m_ac (.a(a), .b(c), .p(ac));
            booth_wallace_mult #(.WA(W), .WB(WC)) m_bd (.a(b), .b(d), .p(bd));
            booth_wallace_mult #(.WA(W), .WB(WC)) m_ad (.a(a), .b(d), .p(ad));
            booth_wallace_mult #(.WA(W), .WB(WC)) m_bc (.a(b), .b(c), .p(bc));
            assign re_full = ac - bd;
            assign im_full = ad + bc;
        end else begin : three
            // The pre-adder results need one more bit than their inputs.
            wire signed [W:0]  a_plus_b  = a + b;
            wire signed [WC:0] d_minus_c = d - c;
            wire signed [WC:0] c_plus_d  = c + d;
            wire signed [W+WC:0] k1, k2, k3;
            booth_wallace_mult #(.WA(W+1), .WB(WC))   m_k1 (.a(a_plus_b), .b(c), .p(k1));
            booth_wallace_mult #(.WA(W),   .WB(WC+1)) m_k2 (.a(a), .b(d_minus_c), .p(k2));
            booth_wallace_mult #(.WA(W),   .WB(WC+1)) m_k3 (.a(b), .b(c_plus_d),  .p(k3));
            assign re_full = k1 - k3;
            assign im_full = k1 + k2;
        end
    endgenerate

    round_sat #(.N(N), .DROP(FC), .W(W), .ROUND(ROUND), .SAT(SAT)) round_re (.v(re_full), .q(re));
    round_sat #(.N(N), .DROP(FC), .W(W), .ROUND(ROUND), .SAT(SAT)) round_im (.v(im_full), .q(im));
endmodule
