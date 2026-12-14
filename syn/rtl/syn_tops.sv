// =============================================================================
// File      syn/rtl/syn_tops.sv                                Tracker: F65 (E11)
// Purpose   Synthesis tops, one per E11 configuration (D20): the generic tile
//           of each design with 2 or 4 VCs on 8x8 parameters (coordinates stay
//           ports), and the design-D controller. Every parameter has the value
//           the experiments use, as a default, so a tool elaborates the top as
//           it is: no tool-specific parameter overrides. The tile instance is
//           u_tile, as in mesh_top, so a SAIF recorded on a mesh tile maps onto
//           it (syn/README.md, power).
// =============================================================================
`timescale 1ns/1ps

// Design A, 2 VCs: regular router, no bypass, XY routing (as in every experiment)
module syn_tile_a_v2
  import noc_pkg::*;
  import sched_pkg::*;
#(
  parameter int MESH_N   = 8,
  parameter int NUM_VC   = 2,
  parameter int VC_DEPTH = 5,
  parameter int ALGO     = RT_XY,
  parameter int DESIGN   = DESIGN_A,
  parameter int B_MAX    = 10,
  parameter int T_MODE   = TM_TIGHT,
  parameter int REGION_N = 4,
  parameter int K_INIT   = k_fixed(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EPOCH    = epoch_len(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EJ_DEPTH = (DESIGN == DESIGN_A) ? 25 : ej_depth_b(NUM_VC, VC_DEPTH, MESH_N, B_MAX, T_MODE),
  parameter int EFW      = $clog2(EJ_DEPTH + 1)
) (
  input  logic             clk_i,
  input  logic             rst_ni,
  input  coord_t           cur_x_i,
  input  coord_t           cur_y_i,
  input  kl_t              plan_i,
  input  logic [1:0]       sum_e_i,
  input  logic [1:0]       sum_s_i,
  output logic [1:0]       sum_o,
  output kl_t              plan_o,
  output logic             tick_o,
  input  flit_t   [3:0]    in_flit_i,
  output credit_t [3:0]    in_credit_o,
  output flit_t   [3:0]    out_flit_o,
  input  credit_t [3:0]    out_credit_i,
  input  la_t     [3:0]    in_la_i,
  output la_t     [3:0]    out_la_o,
  input  cx_t     [3:0]    in_cx_i,
  output cx_t     [3:0]    out_cx_o,
  input  logic             inj_valid_i,
  output logic             inj_ready_o,
  input  flit_t            inj_flit_i,
  output logic             ej_valid_o,
  input  logic             ej_ready_i,
  output flit_t            ej_flit_o,
  output logic [EFW-1:0]   ej_free_o,
  output flit_t            ej_mon_o
);
  tile #(
    .MESH_N   (MESH_N),
    .NUM_VC   (NUM_VC),
    .VC_DEPTH (VC_DEPTH),
    .ALGO     (ALGO),
    .DESIGN   (DESIGN),
    .B_MAX    (B_MAX),
    .T_MODE   (T_MODE),
    .REGION_N (REGION_N),
    .K_INIT   (K_INIT),
    .EPOCH    (EPOCH),
    .EJ_DEPTH (EJ_DEPTH)
  ) u_tile (.*);
endmodule

// Design A, 4 VCs: regular router, no bypass, XY routing (as in every experiment)
module syn_tile_a_v4
  import noc_pkg::*;
  import sched_pkg::*;
#(
  parameter int MESH_N   = 8,
  parameter int NUM_VC   = 4,
  parameter int VC_DEPTH = 5,
  parameter int ALGO     = RT_XY,
  parameter int DESIGN   = DESIGN_A,
  parameter int B_MAX    = 10,
  parameter int T_MODE   = TM_TIGHT,
  parameter int REGION_N = 4,
  parameter int K_INIT   = k_fixed(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EPOCH    = epoch_len(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EJ_DEPTH = (DESIGN == DESIGN_A) ? 25 : ej_depth_b(NUM_VC, VC_DEPTH, MESH_N, B_MAX, T_MODE),
  parameter int EFW      = $clog2(EJ_DEPTH + 1)
) (
  input  logic             clk_i,
  input  logic             rst_ni,
  input  coord_t           cur_x_i,
  input  coord_t           cur_y_i,
  input  kl_t              plan_i,
  input  logic [1:0]       sum_e_i,
  input  logic [1:0]       sum_s_i,
  output logic [1:0]       sum_o,
  output kl_t              plan_o,
  output logic             tick_o,
  input  flit_t   [3:0]    in_flit_i,
  output credit_t [3:0]    in_credit_o,
  output flit_t   [3:0]    out_flit_o,
  input  credit_t [3:0]    out_credit_i,
  input  la_t     [3:0]    in_la_i,
  output la_t     [3:0]    out_la_o,
  input  cx_t     [3:0]    in_cx_i,
  output cx_t     [3:0]    out_cx_o,
  input  logic             inj_valid_i,
  output logic             inj_ready_o,
  input  flit_t            inj_flit_i,
  output logic             ej_valid_o,
  input  logic             ej_ready_i,
  output flit_t            ej_flit_o,
  output logic [EFW-1:0]   ej_free_o,
  output flit_t            ej_mon_o
);
  tile #(
    .MESH_N   (MESH_N),
    .NUM_VC   (NUM_VC),
    .VC_DEPTH (VC_DEPTH),
    .ALGO     (ALGO),
    .DESIGN   (DESIGN),
    .B_MAX    (B_MAX),
    .T_MODE   (T_MODE),
    .REGION_N (REGION_N),
    .K_INIT   (K_INIT),
    .EPOCH    (EPOCH),
    .EJ_DEPTH (EJ_DEPTH)
  ) u_tile (.*);
endmodule

// Design B, 2 VCs: BuffeRS: one global timetable, minimal adaptive routing
module syn_tile_b_v2
  import noc_pkg::*;
  import sched_pkg::*;
#(
  parameter int MESH_N   = 8,
  parameter int NUM_VC   = 2,
  parameter int VC_DEPTH = 5,
  parameter int ALGO     = RT_ADAPTIVE,
  parameter int DESIGN   = DESIGN_B,
  parameter int B_MAX    = 10,
  parameter int T_MODE   = TM_TIGHT,
  parameter int REGION_N = 4,
  parameter int K_INIT   = k_fixed(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EPOCH    = epoch_len(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EJ_DEPTH = (DESIGN == DESIGN_A) ? 25 : ej_depth_b(NUM_VC, VC_DEPTH, MESH_N, B_MAX, T_MODE),
  parameter int EFW      = $clog2(EJ_DEPTH + 1)
) (
  input  logic             clk_i,
  input  logic             rst_ni,
  input  coord_t           cur_x_i,
  input  coord_t           cur_y_i,
  input  kl_t              plan_i,
  input  logic [1:0]       sum_e_i,
  input  logic [1:0]       sum_s_i,
  output logic [1:0]       sum_o,
  output kl_t              plan_o,
  output logic             tick_o,
  input  flit_t   [3:0]    in_flit_i,
  output credit_t [3:0]    in_credit_o,
  output flit_t   [3:0]    out_flit_o,
  input  credit_t [3:0]    out_credit_i,
  input  la_t     [3:0]    in_la_i,
  output la_t     [3:0]    out_la_o,
  input  cx_t     [3:0]    in_cx_i,
  output cx_t     [3:0]    out_cx_o,
  input  logic             inj_valid_i,
  output logic             inj_ready_o,
  input  flit_t            inj_flit_i,
  output logic             ej_valid_o,
  input  logic             ej_ready_i,
  output flit_t            ej_flit_o,
  output logic [EFW-1:0]   ej_free_o,
  output flit_t            ej_mon_o
);
  tile #(
    .MESH_N   (MESH_N),
    .NUM_VC   (NUM_VC),
    .VC_DEPTH (VC_DEPTH),
    .ALGO     (ALGO),
    .DESIGN   (DESIGN),
    .B_MAX    (B_MAX),
    .T_MODE   (T_MODE),
    .REGION_N (REGION_N),
    .K_INIT   (K_INIT),
    .EPOCH    (EPOCH),
    .EJ_DEPTH (EJ_DEPTH)
  ) u_tile (.*);
endmodule

// Design B, 4 VCs: BuffeRS: one global timetable, minimal adaptive routing
module syn_tile_b_v4
  import noc_pkg::*;
  import sched_pkg::*;
#(
  parameter int MESH_N   = 8,
  parameter int NUM_VC   = 4,
  parameter int VC_DEPTH = 5,
  parameter int ALGO     = RT_ADAPTIVE,
  parameter int DESIGN   = DESIGN_B,
  parameter int B_MAX    = 10,
  parameter int T_MODE   = TM_TIGHT,
  parameter int REGION_N = 4,
  parameter int K_INIT   = k_fixed(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EPOCH    = epoch_len(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EJ_DEPTH = (DESIGN == DESIGN_A) ? 25 : ej_depth_b(NUM_VC, VC_DEPTH, MESH_N, B_MAX, T_MODE),
  parameter int EFW      = $clog2(EJ_DEPTH + 1)
) (
  input  logic             clk_i,
  input  logic             rst_ni,
  input  coord_t           cur_x_i,
  input  coord_t           cur_y_i,
  input  kl_t              plan_i,
  input  logic [1:0]       sum_e_i,
  input  logic [1:0]       sum_s_i,
  output logic [1:0]       sum_o,
  output kl_t              plan_o,
  output logic             tick_o,
  input  flit_t   [3:0]    in_flit_i,
  output credit_t [3:0]    in_credit_o,
  output flit_t   [3:0]    out_flit_o,
  input  credit_t [3:0]    out_credit_i,
  input  la_t     [3:0]    in_la_i,
  output la_t     [3:0]    out_la_o,
  input  cx_t     [3:0]    in_cx_i,
  output cx_t     [3:0]    out_cx_o,
  input  logic             inj_valid_i,
  output logic             inj_ready_o,
  input  flit_t            inj_flit_i,
  output logic             ej_valid_o,
  input  logic             ej_ready_i,
  output flit_t            ej_flit_o,
  output logic [EFW-1:0]   ej_free_o,
  output flit_t            ej_mon_o
);
  tile #(
    .MESH_N   (MESH_N),
    .NUM_VC   (NUM_VC),
    .VC_DEPTH (VC_DEPTH),
    .ALGO     (ALGO),
    .DESIGN   (DESIGN),
    .B_MAX    (B_MAX),
    .T_MODE   (T_MODE),
    .REGION_N (REGION_N),
    .K_INIT   (K_INIT),
    .EPOCH    (EPOCH),
    .EJ_DEPTH (EJ_DEPTH)
  ) u_tile (.*);
endmodule

// Design C, 2 VCs: two-level timetable, fixed k_L = K_FIXED (4 on 8x8)
module syn_tile_c_v2
  import noc_pkg::*;
  import sched_pkg::*;
#(
  parameter int MESH_N   = 8,
  parameter int NUM_VC   = 2,
  parameter int VC_DEPTH = 5,
  parameter int ALGO     = RT_ADAPTIVE,
  parameter int DESIGN   = DESIGN_C,
  parameter int B_MAX    = 10,
  parameter int T_MODE   = TM_TIGHT,
  parameter int REGION_N = 4,
  parameter int K_INIT   = k_fixed(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EPOCH    = epoch_len(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EJ_DEPTH = (DESIGN == DESIGN_A) ? 25 : ej_depth_b(NUM_VC, VC_DEPTH, MESH_N, B_MAX, T_MODE),
  parameter int EFW      = $clog2(EJ_DEPTH + 1)
) (
  input  logic             clk_i,
  input  logic             rst_ni,
  input  coord_t           cur_x_i,
  input  coord_t           cur_y_i,
  input  kl_t              plan_i,
  input  logic [1:0]       sum_e_i,
  input  logic [1:0]       sum_s_i,
  output logic [1:0]       sum_o,
  output kl_t              plan_o,
  output logic             tick_o,
  input  flit_t   [3:0]    in_flit_i,
  output credit_t [3:0]    in_credit_o,
  output flit_t   [3:0]    out_flit_o,
  input  credit_t [3:0]    out_credit_i,
  input  la_t     [3:0]    in_la_i,
  output la_t     [3:0]    out_la_o,
  input  cx_t     [3:0]    in_cx_i,
  output cx_t     [3:0]    out_cx_o,
  input  logic             inj_valid_i,
  output logic             inj_ready_o,
  input  flit_t            inj_flit_i,
  output logic             ej_valid_o,
  input  logic             ej_ready_i,
  output flit_t            ej_flit_o,
  output logic [EFW-1:0]   ej_free_o,
  output flit_t            ej_mon_o
);
  tile #(
    .MESH_N   (MESH_N),
    .NUM_VC   (NUM_VC),
    .VC_DEPTH (VC_DEPTH),
    .ALGO     (ALGO),
    .DESIGN   (DESIGN),
    .B_MAX    (B_MAX),
    .T_MODE   (T_MODE),
    .REGION_N (REGION_N),
    .K_INIT   (K_INIT),
    .EPOCH    (EPOCH),
    .EJ_DEPTH (EJ_DEPTH)
  ) u_tile (.*);
endmodule

// Design C, 4 VCs: two-level timetable, fixed k_L = K_FIXED (4 on 8x8)
module syn_tile_c_v4
  import noc_pkg::*;
  import sched_pkg::*;
#(
  parameter int MESH_N   = 8,
  parameter int NUM_VC   = 4,
  parameter int VC_DEPTH = 5,
  parameter int ALGO     = RT_ADAPTIVE,
  parameter int DESIGN   = DESIGN_C,
  parameter int B_MAX    = 10,
  parameter int T_MODE   = TM_TIGHT,
  parameter int REGION_N = 4,
  parameter int K_INIT   = k_fixed(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EPOCH    = epoch_len(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EJ_DEPTH = (DESIGN == DESIGN_A) ? 25 : ej_depth_b(NUM_VC, VC_DEPTH, MESH_N, B_MAX, T_MODE),
  parameter int EFW      = $clog2(EJ_DEPTH + 1)
) (
  input  logic             clk_i,
  input  logic             rst_ni,
  input  coord_t           cur_x_i,
  input  coord_t           cur_y_i,
  input  kl_t              plan_i,
  input  logic [1:0]       sum_e_i,
  input  logic [1:0]       sum_s_i,
  output logic [1:0]       sum_o,
  output kl_t              plan_o,
  output logic             tick_o,
  input  flit_t   [3:0]    in_flit_i,
  output credit_t [3:0]    in_credit_o,
  output flit_t   [3:0]    out_flit_o,
  input  credit_t [3:0]    out_credit_i,
  input  la_t     [3:0]    in_la_i,
  output la_t     [3:0]    out_la_o,
  input  cx_t     [3:0]    in_cx_i,
  output cx_t     [3:0]    out_cx_o,
  input  logic             inj_valid_i,
  output logic             inj_ready_o,
  input  flit_t            inj_flit_i,
  output logic             ej_valid_o,
  input  logic             ej_ready_i,
  output flit_t            ej_flit_o,
  output logic [EFW-1:0]   ej_free_o,
  output flit_t            ej_mon_o
);
  tile #(
    .MESH_N   (MESH_N),
    .NUM_VC   (NUM_VC),
    .VC_DEPTH (VC_DEPTH),
    .ALGO     (ALGO),
    .DESIGN   (DESIGN),
    .B_MAX    (B_MAX),
    .T_MODE   (T_MODE),
    .REGION_N (REGION_N),
    .K_INIT   (K_INIT),
    .EPOCH    (EPOCH),
    .EJ_DEPTH (EJ_DEPTH)
  ) u_tile (.*);
endmodule

// Design D, 2 VCs: two-level timetable with the demand counter and controller node
module syn_tile_d_v2
  import noc_pkg::*;
  import sched_pkg::*;
#(
  parameter int MESH_N   = 8,
  parameter int NUM_VC   = 2,
  parameter int VC_DEPTH = 5,
  parameter int ALGO     = RT_ADAPTIVE,
  parameter int DESIGN   = DESIGN_D,
  parameter int B_MAX    = 10,
  parameter int T_MODE   = TM_TIGHT,
  parameter int REGION_N = 4,
  parameter int K_INIT   = k_fixed(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EPOCH    = epoch_len(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EJ_DEPTH = (DESIGN == DESIGN_A) ? 25 : ej_depth_b(NUM_VC, VC_DEPTH, MESH_N, B_MAX, T_MODE),
  parameter int EFW      = $clog2(EJ_DEPTH + 1)
) (
  input  logic             clk_i,
  input  logic             rst_ni,
  input  coord_t           cur_x_i,
  input  coord_t           cur_y_i,
  input  kl_t              plan_i,
  input  logic [1:0]       sum_e_i,
  input  logic [1:0]       sum_s_i,
  output logic [1:0]       sum_o,
  output kl_t              plan_o,
  output logic             tick_o,
  input  flit_t   [3:0]    in_flit_i,
  output credit_t [3:0]    in_credit_o,
  output flit_t   [3:0]    out_flit_o,
  input  credit_t [3:0]    out_credit_i,
  input  la_t     [3:0]    in_la_i,
  output la_t     [3:0]    out_la_o,
  input  cx_t     [3:0]    in_cx_i,
  output cx_t     [3:0]    out_cx_o,
  input  logic             inj_valid_i,
  output logic             inj_ready_o,
  input  flit_t            inj_flit_i,
  output logic             ej_valid_o,
  input  logic             ej_ready_i,
  output flit_t            ej_flit_o,
  output logic [EFW-1:0]   ej_free_o,
  output flit_t            ej_mon_o
);
  tile #(
    .MESH_N   (MESH_N),
    .NUM_VC   (NUM_VC),
    .VC_DEPTH (VC_DEPTH),
    .ALGO     (ALGO),
    .DESIGN   (DESIGN),
    .B_MAX    (B_MAX),
    .T_MODE   (T_MODE),
    .REGION_N (REGION_N),
    .K_INIT   (K_INIT),
    .EPOCH    (EPOCH),
    .EJ_DEPTH (EJ_DEPTH)
  ) u_tile (.*);
endmodule

// Design D, 4 VCs: two-level timetable with the demand counter and controller node
module syn_tile_d_v4
  import noc_pkg::*;
  import sched_pkg::*;
#(
  parameter int MESH_N   = 8,
  parameter int NUM_VC   = 4,
  parameter int VC_DEPTH = 5,
  parameter int ALGO     = RT_ADAPTIVE,
  parameter int DESIGN   = DESIGN_D,
  parameter int B_MAX    = 10,
  parameter int T_MODE   = TM_TIGHT,
  parameter int REGION_N = 4,
  parameter int K_INIT   = k_fixed(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EPOCH    = epoch_len(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int EJ_DEPTH = (DESIGN == DESIGN_A) ? 25 : ej_depth_b(NUM_VC, VC_DEPTH, MESH_N, B_MAX, T_MODE),
  parameter int EFW      = $clog2(EJ_DEPTH + 1)
) (
  input  logic             clk_i,
  input  logic             rst_ni,
  input  coord_t           cur_x_i,
  input  coord_t           cur_y_i,
  input  kl_t              plan_i,
  input  logic [1:0]       sum_e_i,
  input  logic [1:0]       sum_s_i,
  output logic [1:0]       sum_o,
  output kl_t              plan_o,
  output logic             tick_o,
  input  flit_t   [3:0]    in_flit_i,
  output credit_t [3:0]    in_credit_o,
  output flit_t   [3:0]    out_flit_o,
  input  credit_t [3:0]    out_credit_i,
  input  la_t     [3:0]    in_la_i,
  output la_t     [3:0]    out_la_o,
  input  cx_t     [3:0]    in_cx_i,
  output cx_t     [3:0]    out_cx_o,
  input  logic             inj_valid_i,
  output logic             inj_ready_o,
  input  flit_t            inj_flit_i,
  output logic             ej_valid_o,
  input  logic             ej_ready_i,
  output flit_t            ej_flit_o,
  output logic [EFW-1:0]   ej_free_o,
  output flit_t            ej_mon_o
);
  tile #(
    .MESH_N   (MESH_N),
    .NUM_VC   (NUM_VC),
    .VC_DEPTH (VC_DEPTH),
    .ALGO     (ALGO),
    .DESIGN   (DESIGN),
    .B_MAX    (B_MAX),
    .T_MODE   (T_MODE),
    .REGION_N (REGION_N),
    .K_INIT   (K_INIT),
    .EPOCH    (EPOCH),
    .EJ_DEPTH (EJ_DEPTH)
  ) u_tile (.*);
endmodule

// The design-D controller (one per chip, in mesh_top), 8x8 parameters
module syn_ctrl
  import sched_pkg::*;
#(
  parameter int MESH_N   = 8,
  parameter int REGION_N = 4,
  parameter int B_MAX    = 10,
  parameter int T_MODE   = TM_TIGHT,
  parameter int K_INIT   = k_fixed(MESH_N, REGION_N, B_MAX, T_MODE),
  parameter int K_LO     = K_MIN,
  parameter int K_HI     = k_max(MESH_N)
) (
  input  logic        clk_i,
  input  logic        rst_ni,
  input  logic        tick_i,
  input  logic [1:0]  sum_i,
  input  logic        policy_i,
  input  logic        damp_i,
  output kl_t         plan_o
);
  sched_ctrl #(
    .MESH_N   (MESH_N),
    .REGION_N (REGION_N),
    .K_INIT   (K_INIT),
    .K_LO     (K_LO),
    .K_HI     (K_HI)
  ) u_ctrl (.*);
endmodule
