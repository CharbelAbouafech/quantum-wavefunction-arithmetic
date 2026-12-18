`timescale 1ns/1ps
// Rounding and overflow unit.
// Drops the low DROP bits of v (rounding), then fits the result in W bits.
//
//   ROUND = 0  truncate: just drop the bits
//   ROUND = 1  half up: add half an LSB, then drop the bits
//   ROUND = 2  nearest even: round to nearest, exact ties go to the even value
//   SAT   = 1  saturate: clamp to the largest or smallest W-bit value
//   SAT   = 0  wrap: keep the low W bits
module round_sat #(
    parameter N = 38, parameter DROP = 16, parameter W = 18,
    parameter ROUND = 2, parameter SAT = 1
) (
    input  wire signed [N-1:0] v,
    output wire signed [W-1:0] q
);
    localparam M = N - DROP + 1;                 // one spare bit for the round-up

    wire guard  = v[DROP-1];                     // first dropped bit (half an LSB)
    wire sticky = |v[DROP-2:0];                  // any lower dropped bit set
    wire lsb    = v[DROP];                       // last kept bit
    wire round_up = (ROUND == 1) ? guard
                  : (ROUND == 2) ? (guard & (sticky | lsb))
                  : 1'b0;

    wire signed [M-1:0] kept    = {v[N-1], v[N-1:DROP]};
    wire signed [M-1:0] rounded = kept + {{(M-1){1'b0}}, round_up};

    wire signed [M-1:0] biggest  =  {{(M-W+1){1'b0}}, {(W-1){1'b1}}};
    wire signed [M-1:0] smallest = ~biggest;
    wire too_big   = rounded > biggest;
    wire too_small = rounded < smallest;

    assign q = (SAT != 0 && too_big)   ? biggest[W-1:0]
             : (SAT != 0 && too_small) ? smallest[W-1:0]
             : rounded[W-1:0];
endmodule
