`timescale 1ns/1ps
// Signed multiplier: p = a * b, with a of WA bits and b of WB bits.
//
//   1. Radix-4 Booth recoding of b: two bits at a time become a digit in
//      {-2, -1, 0, +1, +2}, so there are only WB/2 partial products.
//   2. Wallace tree: layers of 3:2 counters (full adders) reduce all the
//      partial products to two rows, with no carry propagation.
//   3. Block carry-lookahead adder (4-bit lookahead blocks): adds the last two rows.
//
// A negative digit needs -x = ~x + 1. The "~x" goes in the partial product
// and all the "+1"s are collected in one extra row.
module booth_wallace_mult #(parameter WA = 8, parameter WB = 8) (
    input  wire signed [WA-1:0]    a,
    input  wire signed [WB-1:0]    b,
    output wire signed [WA+WB-1:0] p
);
    localparam WBE  = WB + (WB % 2);   // b sign-extended to an even width
    localparam ND   = WBE / 2;         // number of Booth digits
    localparam P    = WA + WB;         // product width
    localparam ROWS = ND + 1;          // partial products + the "+1" row

    // Number of rows left after s layers of 3:2 counters.
    function integer rows_after;
        input integer start, s;
        integer k, r;
        begin
            r = start;
            for (k = 0; k < s; k = k + 1) r = 2 * (r / 3) + (r % 3);
            rows_after = r;
        end
    endfunction

    // Number of layers needed to get down to two rows.
    function integer layers_needed;
        input integer start;
        integer r;
        begin
            r = start;
            layers_needed = 0;
            while (r > 2) begin
                r = 2 * (r / 3) + (r % 3);
                layers_needed = layers_needed + 1;
            end
        end
    endfunction

    localparam LAYERS = layers_needed(ROWS);

    wire signed [WBE-1:0] b_even = b;                  // sign extension
    wire        [WBE:0]   b_pad  = {b_even, 1'b0};     // b with a 0 on the right

    wire [P-1:0] row [0:LAYERS][0:ROWS-1];             // row[layer][index]
    wire [P-1:0] plus_ones;

    genvar i, s, n;
    generate
        // ---- Booth partial products ----
        for (i = 0; i < ND; i = i + 1) begin : booth
            wire [2:0] t = b_pad[2*i+2:2*i];           // b[2i+1], b[2i], b[2i-1]
            wire one = t[1] ^ t[0];                    // digit is +1 or -1
            wire two = (t == 3'b011) | (t == 3'b100);  // digit is +2 or -2
            wire neg = t[2] & ~(t[1] & t[0]);          // digit is negative
            wire signed [WA:0] magnitude = two ? {a, 1'b0}
                                         : one ? {a[WA-1], a}
                                         : {(WA+1){1'b0}};
            wire [WA:0]  chosen   = neg ? ~magnitude : magnitude;
            wire [P-1:0] extended = {{(P-WA-1){chosen[WA]}}, chosen};
            assign row[0][i]      = extended << (2*i);
            assign plus_ones[2*i]   = neg;
            assign plus_ones[2*i+1] = 1'b0;
        end
        for (i = 2*ND; i < P; i = i + 1) begin : pad
            assign plus_ones[i] = 1'b0;
        end
        assign row[0][ND] = plus_ones;

        // ---- Wallace tree ----
        for (s = 0; s < LAYERS; s = s + 1) begin : layer
            localparam R = rows_after(ROWS, s);        // rows entering this layer
            for (n = 0; n < R / 3; n = n + 1) begin : counter
                wire [P-1:0] x = row[s][3*n];
                wire [P-1:0] y = row[s][3*n+1];
                wire [P-1:0] z = row[s][3*n+2];
                wire [P-1:0] carry = (x & y) | (x & z) | (y & z);
                assign row[s+1][2*n]   = x ^ y ^ z;                // sum bits
                assign row[s+1][2*n+1] = {carry[P-2:0], 1'b0};     // carries, one place left
            end
            for (n = 0; n < R % 3; n = n + 1) begin : pass     // rows left over
                assign row[s+1][2*(R/3)+n] = row[s][3*(R/3)+n];
            end
        end
    endgenerate

    // ---- final carry-lookahead adder ----
    wire [P-1:0] total;
    cla_adder #(.N(P)) final_adder (.x(row[LAYERS][0]), .y(row[LAYERS][1]),
                                    .cin(1'b0), .sum(total));
    assign p = total;
endmodule
