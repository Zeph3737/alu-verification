// Drive each combination once. The Python reference computes expectations separately.
`timescale 1ns/1ps
module drive;
    reg [3:0] a, b;
    reg [2:0] op;
    wire [3:0] y;
    integer i, j, k;
    alu4 dut (.a(a), .b(b), .op(op), .y(y));
    initial begin
        for (k = 0; k < 8; k = k + 1)
            for (i = 0; i < 16; i = i + 1)
                for (j = 0; j < 16; j = j + 1) begin
                    op = k;
                    a = i;
                    b = j;
                    #1;
                    $display("VECTOR %0d %0d %0d %04b", k, i, j, y);
                end
        $finish;
    end
endmodule
