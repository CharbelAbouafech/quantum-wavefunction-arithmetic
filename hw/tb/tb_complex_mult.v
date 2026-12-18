// Testbench: reads test vectors written by the Python model and checks every
// output bit of the complex multiplier.
//
// Each line of the vector file is one hex number packing
//     {a, b, c, d, expected_re, expected_im}
// The file is vec.hex in the current folder, or +vec=<file> if given.
// Prints one line starting with PASS or FAIL.
`timescale 1ns/1ps
module tb_complex_mult;
    parameter W = 18;
    parameter WC = 18;
    parameter DESIGN = 4;
    parameter ROUND = 2;
    parameter SAT = 1;
    parameter MAXVEC = 20000;

    localparam T = 4 * W + 2 * WC;

    reg [T-1:0] vectors [0:MAXVEC-1];
    reg [8*256-1:0] file_name;

    reg  signed [W-1:0]  a, b;
    reg  signed [WC-1:0] c, d;
    reg  signed [W-1:0]  expected_re, expected_im;
    wire signed [W-1:0]  re, im;

    complex_mult #(.W(W), .WC(WC), .DESIGN(DESIGN), .ROUND(ROUND), .SAT(SAT))
        dut (.a(a), .b(b), .c(c), .d(d), .re(re), .im(im));

    integer i, count, errors;

    initial begin
        if (!$value$plusargs("vec=%s", file_name)) file_name = "vec.hex";
        for (i = 0; i < MAXVEC; i = i + 1) vectors[i] = {T{1'bx}};
        $readmemh(file_name, vectors);

        count = 0;
        errors = 0;
        for (i = 0; i < MAXVEC && vectors[i][0] !== 1'bx; i = i + 1) begin
            {a, b, c, d, expected_re, expected_im} = vectors[i];
            #1;
            if (re !== expected_re || im !== expected_im) begin
                errors = errors + 1;
                if (errors <= 5)
                    $display("  mismatch at vector %0d: a=%0d b=%0d c=%0d d=%0d  got re=%0d im=%0d  expected re=%0d im=%0d",
                             i, a, b, c, d, re, im, expected_re, expected_im);
            end
            count = count + 1;
        end

        if (count == 0)
            $display("FAIL no vectors read  W=%0d WC=%0d DESIGN=%0d ROUND=%0d SAT=%0d", W, WC, DESIGN, ROUND, SAT);
        else if (errors == 0)
            $display("PASS %0d vectors  W=%0d WC=%0d DESIGN=%0d ROUND=%0d SAT=%0d", count, W, WC, DESIGN, ROUND, SAT);
        else
            $display("FAIL %0d of %0d vectors wrong  W=%0d WC=%0d DESIGN=%0d ROUND=%0d SAT=%0d", errors, count, W, WC, DESIGN, ROUND, SAT);
        $finish;
    end
endmodule
