`timescale 1ns/1ps
// Synthesis wrapper: registers on the inputs and outputs, so timing is
// measured from register to register through the multiplier.
module complex_mult_top #(
    parameter W = 18, parameter WC = 18,
    parameter DESIGN = 4, parameter ROUND = 2, parameter SAT = 1
) (
    input  wire                 clk,
    input  wire signed [W-1:0]  a, b,
    input  wire signed [WC-1:0] c, d,
    output reg  signed [W-1:0]  re, im
);
    reg  signed [W-1:0]  a_r, b_r;
    reg  signed [WC-1:0] c_r, d_r;
    wire signed [W-1:0]  re_w, im_w;

    complex_mult #(.W(W), .WC(WC), .DESIGN(DESIGN), .ROUND(ROUND), .SAT(SAT))
        core (.a(a_r), .b(b_r), .c(c_r), .d(d_r), .re(re_w), .im(im_w));

    always @(posedge clk) begin
        a_r <= a;  b_r <= b;  c_r <= c;  d_r <= d;
        re  <= re_w;  im <= im_w;
    end
endmodule
