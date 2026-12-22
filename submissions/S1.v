module alu4(
input  [3:0] a,
input  [3:0] b,
input  [2:0] op,
output [3:0] y
);
assign y = (op == 3'd0) ? (a + b) :
           (op == 3'd1) ? (a - b) :
           (op == 3'd2) ? (a & b) :
           (op == 3'd3) ? (a | b) :
           (op == 3'd4) ? (($signed(a) < $signed(b)) ? 4'b0001 : 4'b0000) :
                          4'b0000;

endmodule
