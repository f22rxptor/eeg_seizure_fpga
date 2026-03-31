`timescale 1ns / 1ps
//=============================================================
// cnn_accelerator_tb.v
// Testbench for EEG CNN Accelerator
// Project: FPGA-Based Epileptic Seizure Detection
// Team:    M. Vivek Adithya, Abhishek Kumar
// Inst:    Anurag University, Hyderabad
//=============================================================

module cnn_accelerator_tb;

    // ── Signals ───────────────────────────────────────────────
    reg         clk;
    reg         rst;
    reg  [7:0]  eeg_in;
    wire [3:0]  result;

    // ── Instantiate DUT ───────────────────────────────────────
    cnn_accelerator uut (
        .clk    (clk),
        .rst    (rst),
        .eeg_in (eeg_in),
        .result (result)
    );

    // ── Clock: 100 MHz (10 ns period) ─────────────────────────
    initial clk = 0;
    always  #5 clk = ~clk;

    // ── Result decode task ────────────────────────────────────
    task print_result;
        input [7:0] inp;
        input [3:0] res;
        reg [63:0] state;
        begin
            case (res)
                4'b0001: $display("  ✅ NORMAL   | eeg_in=%b | result=%b", inp, res);
                4'b0011: $display("  ⚠️  WARNING  | eeg_in=%b | result=%b", inp, res);
                4'b0111: $display("  🔴 HIGH RISK | eeg_in=%b | result=%b", inp, res);
                4'b1111: $display("  🚨 SEIZURE  | eeg_in=%b | result=%b", inp, res);
                default: $display("  ❓ UNKNOWN  | eeg_in=%b | result=%b", inp, res);
            endcase
        end
    endtask

    // ── Stimulus ──────────────────────────────────────────────
    initial begin
        $display("============================================");
        $display(" EEG CNN Accelerator Testbench");
        $display(" M. Vivek Adithya & Abhishek Kumar");
        $display("============================================");

        // Reset
        rst    = 1;
        eeg_in = 8'b00000000;
        #20;
        rst = 0;
        #10;

        // TC1: Normal EEG — low amplitude inter-ictal
        $display("\n[TC1] Normal EEG pattern:");
        eeg_in = 8'b00010001;
        #100;
        print_result(eeg_in, result);

        // TC2: Mild abnormality
        $display("\n[TC2] Mild abnormal pattern:");
        eeg_in = 8'b00110011;
        #100;
        print_result(eeg_in, result);

        // TC3: Warning — pre-ictal
        $display("\n[TC3] Warning / pre-ictal:");
        eeg_in = 8'b01010101;
        #100;
        print_result(eeg_in, result);

        // TC4: Seizure — ictal spike-wave
        $display("\n[TC4] Seizure / ictal pattern:");
        eeg_in = 8'b11111111;
        #100;
        print_result(eeg_in, result);

        // TC5: Return to normal
        $display("\n[TC5] Return to normal:");
        eeg_in = 8'b00000100;
        #100;
        print_result(eeg_in, result);

        #50;
        $display("\n============================================");
        $display(" Simulation complete.");
        $display("============================================");
        $finish;
    end

    // ── Waveform dump ─────────────────────────────────────────
    initial begin
        $dumpfile("cnn_accelerator_tb.vcd");
        $dumpvars(0, cnn_accelerator_tb);
    end

endmodule
