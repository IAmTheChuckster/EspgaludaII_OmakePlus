! Omake Plus: the cancel multiplier is part of the HUD. At GREEN_FULL green gems it reads x500;
! dropping below that restarts the count. Loaded at ROM 0x50a00, run at 0x80050a00.
! +0x00: wraps bscore.s's per-frame routine (keeps the count up to date)
! +0x80: wraps the HUD's gold counter draw, so the multiplier appears, moves and fades with it
! state, 0x20 bytes per player: +4 count, +8 "was full"
    .equ GREEN_FULL, 500
    .equ MULT_FULL, 500
    .equ DX, -6              ! player 1: the "x", pixels right of the gold number
    .equ DY, 18              ! pixels below the gold number
    .equ DX2, 72             ! player 2: the last digit, pixels right of the given x
    .equ STEP, 12            ! glyph spacing
    .align 2
frame:
    sts.l pr,@-r15
    mov.l k_frame,r0
    jsr @r0
    nop
    mov.l r0,@-r15
    mov.l k_p1,r4
    mov.l k_state,r5
    bsr update
    nop
    mov.l k_p2,r4
    mov.l k_state,r5
    bsr update
    add #32,r5
    mov.l @r15+,r0
    lds.l @r15+,pr
    rts
    nop
update:                      ! r4 = gauge, r5 = state
    mov.l @(16,r4),r0        ! score 0 = new game
    tst r0,r0
    bf 1f
    mov.l r0,@(4,r5)
1:  add #114,r4
    mov.w @r4,r1             ! green gems held
    mov.w w_green,r0
    cmp/ge r0,r1
    bf 2f
    mov #1,r0
    rts
    mov.l r0,@(8,r5)
2:  mov.l @(8,r5),r0
    cmp/eq #1,r0
    bf 3f
    mov #0,r0                ! dropped below full: start again
    mov.l r0,@(8,r5)
    mov.l r0,@(4,r5)
3:  rts
    nop
w_green:  .word GREEN_FULL
    .align 2
k_frame:  .long 0x80050700
k_state:  .long 0x0c050c00
k_p1:     .long 0x0c37d6fc
k_p2:     .long 0x0c37d89c

! r4 = gold gems, r5 = x, r6 = y (16.16), r7 = 0 left side / else right side, @r15 = fade,
! the caller's @(20,r14) = gauge
    .align 7
hud:
    sts.l pr,@-r15
    mov.l r8,@-r15
    mov.l r9,@-r15
    mov.l r10,@-r15
    mov.l r11,@-r15
    mov.l r12,@-r15
    mov.l r13,@-r15
    mov r5,r8
    mov r6,r9
    mov r7,r10
    mov.l @(28,r15),r11
    mov.l r11,@-r15
    mov.l h_gold,r0
    jsr @r0                  ! the game's gold counter
    nop
    add #4,r15
    mov.l h_mode,r0
    mov.l @r0,r0
    cmp/eq #1,r0
    bf done
    mov.l @(20,r14),r12      ! gauge
    mov.w h_gplayer,r0
    mov.l @(r0,r12),r1
    tst r1,r1
    bt done
    mov.w h_kakusei,r0
    mov.b @(r0,r1),r0
    tst r0,r0
    bf done
    mov.l h_state,r2
    mov.l h_p1,r0
    cmp/eq r0,r12
    bt 1f
    add #32,r2
1:  add #114,r12
    mov.w @r12,r1            ! green gems held
    mov.w h_green,r0
    cmp/ge r0,r1
    bf 2f
    mov.w h_multfull,r13
    bra 3f
    nop
2:  mov.l @(4,r2),r13        ! r13 = number to show
    tst r13,r13
    bf 3f
    mov #1,r13
3:  mov.w h_255,r0           ! r11 = opacity, as the HUD's own
    sub r11,r0
    mov r0,r11
    mov #32,r0
    cmp/ge r0,r11
    bt 4f
    mov r0,r11
4:  mov.l h_dy,r0
    sub r0,r9
    mov #1,r12               ! r12 = divisor of the first digit
    mov #1,r1                ! r1 = digits
    mov #10,r0
    cmp/ge r0,r13
    bf 5f
    mov #10,r12
    mov #2,r1
    mov #100,r0
    cmp/ge r0,r13
    bf 5f
    mov #100,r12
    mov #3,r1
5:  tst r10,r10
    bf 6f
    mov.l h_dx,r0
    bra 7f
    add r0,r8
6:  mov.l h_step,r0          ! right side: end where the gold number ends
    mul.l r0,r1
    sts macl,r0
    sub r0,r8
    mov.l h_dx2,r0
    add r0,r8
7:  mov.w h_glyph,r4         ! "x"; the digits follow it in the sprite table
    bsr put
    nop
digit:
    mov.w h_glyph,r4
    add #1,r4
8:  cmp/ge r12,r13
    bf 9f
    sub r12,r13
    bra 8b
    add #1,r4
9:  mov.l h_step,r0
    bsr put
    add r0,r8
    mov r12,r0
    cmp/eq #1,r0
    bt done
    cmp/eq #10,r0
    bt.s digit
    mov #1,r12
    bra digit
    mov #10,r12
done:
    mov.l @r15+,r13
    mov.l @r15+,r12
    mov.l @r15+,r11
    mov.l @r15+,r10
    mov.l @r15+,r9
    mov.l @r15+,r8
    lds.l @r15+,pr
    rts
    nop

put:                         ! draw sprite r4 at (r8, r9)
    sts.l pr,@-r15
    mov r8,r5
    mov r9,r6
    mov.w h_layer,r7
    mov.l h_sprite,r0
    jsr @r0
    nop
    mov.l r0,@-r15
    mov r0,r4
    mov.l h_colour,r5
    mov.l h_tint,r0
    jsr @r0
    nop
    mov.l @r15+,r4
    mov.w h_255,r0
    cmp/ge r0,r11
    bt 1f
    mov #0,r0
    mov.l r0,@-r15
    mov #2,r5
    mov #3,r6
    mov.l h_alpha,r0
    jsr @r0
    mov r11,r7
    add #4,r15
1:  lds.l @r15+,pr
    rts
    nop

h_gplayer:  .word 0xc4
h_kakusei:  .word 0x140
h_green:    .word GREEN_FULL
h_multfull: .word MULT_FULL
h_255:      .word 255
h_glyph:    .word 0x30bb     ! the game's mid-size "x" numbers (x50 to x99)
h_layer:    .word 0xf0       ! the HUD's layer
    .align 2
h_gold:   .long 0x0c0e1380
h_mode:   .long 0x0c050f00
h_state:  .long 0x0c050c00
h_p1:     .long 0x0c37d6fc
h_dx:     .long DX * 65536
h_dx2:    .long DX2 * 65536
h_dy:     .long DY * 65536
h_step:   .long STEP * 65536
h_sprite: .long 0x0c061f10
h_tint:   .long 0x0c05ce58
h_colour: .long 0x707070
h_alpha:  .long 0x0c05cf54
