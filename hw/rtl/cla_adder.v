`timescale 1ns/1ps
// Block carry-lookahead adder, N bits.
// Built from 4-bit lookahead blocks: inside a block every carry is computed
// directly from the generate (g) and propagate (p) signals, with no ripple.
// The carry then ripples from one 4-bit block to the next, so this is a
// one-level (block) carry-lookahead adder, not a log-depth one.
module cla_adder #(parameter N = 16) (
    input  wire [N-1:0] x,
    input  wire [N-1:0] y,
    input  wire         cin,
    output wire [N-1:0] sum
);
    localparam NB = (N + 3) / 4;     // number of 4-bit blocks
    localparam NP = NB * 4;          // width padded to a multiple of 4

    wire [NP-1:0] xp = x;            // zero-extended
    wire [NP-1:0] yp = y;
    wire [NP-1:0] g = xp & yp;       // this bit generates a carry
    wire [NP-1:0] p = xp ^ yp;       // this bit propagates a carry
    wire [NP-1:0] s;
    wire [NB:0]   c;                 // carry into each block
    assign c[0] = cin;

    genvar k;
    generate
        for (k = 0; k < NB; k = k + 1) begin : blk
            wire [3:0] gg = g[4*k+3:4*k];
            wire [3:0] pp = p[4*k+3:4*k];
            wire c0 = c[k];
            wire c1 = gg[0] | (pp[0] & c0);
            wire c2 = gg[1] | (pp[1] & gg[0]) | (pp[1] & pp[0] & c0);
            wire c3 = gg[2] | (pp[2] & gg[1]) | (pp[2] & pp[1] & gg[0])
                            | (pp[2] & pp[1] & pp[0] & c0);
            assign c[k+1] = gg[3] | (pp[3] & gg[2]) | (pp[3] & pp[2] & gg[1])
                                  | (pp[3] & pp[2] & pp[1] & gg[0])
                                  | (pp[3] & pp[2] & pp[1] & pp[0] & c0);
            assign s[4*k+3:4*k] = pp ^ {c3, c2, c1, c0};
        end
    endgenerate

    assign sum = s[N-1:0];
endmodule
