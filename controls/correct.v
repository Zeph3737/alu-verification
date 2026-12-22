// Known-good control. Excluded from generated samples.
module alu4(input [3:0] a, input [3:0] b, input [2:0] op, output [3:0] y);
    reg [3:0] result;
    assign y = result;
    always @* begin
        case (op)
            3'd0: result = a + b;
            3'd1: result = a - b;
            3'd2: result = a & b;
            3'd3: result = a | b;
            3'd4: result = {3'b000, ($signed(a) < $signed(b))};
            default: result = 4'b0000;
        endcase
    end
endmodule
