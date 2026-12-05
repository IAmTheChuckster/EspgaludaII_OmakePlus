! wrapper for the title overlay task (r4 = task argument)
    mov.l r8,@-r15
    mov.l r9,@-r15
    sts.l pr,@-r15
    mov.l k_orig,r0
    jsr @r0
    nop
    mov.l k_var,r8          ! +0 mode, +4 last frame, +8 last input
    mov.l k_frame,r1
    mov.l @r1,r1
    mov.l @(4,r8),r2
    mov.l r1,@(4,r8)
    mov r1,r3
    sub r2,r3               ! frames since last call
    mov #2,r0
    cmp/hi r0,r3
    bf 1f
    mov #0,r0               ! menu just appeared: default Original
    mov.l r0,@r8
1:  mov.l k_credit,r0
    jsr @r0
    mov #0,r4
    tst r0,r0
    bt 9f
    mov.l k_input,r1
    mov.b @r1,r0
    and #3,r0
    mov r0,r2
    mov.l @(8,r8),r3
    mov.l r2,@(8,r8)
    not r3,r3
    and r3,r2               ! newly pressed
    mov r2,r0
    tst #1,r0
    bt 2f
    mov #0,r1
    mov.l r1,@r8
2:  tst #2,r0
    bt 3f
    mov #1,r1
    mov.l r1,@r8
3:  mov.l @r8,r9
    mov.l k_color,r0
    mov.l k_white,r4
    tst r9,r9
    bf 6f
    mov.l k_gold,r4
6:  jsr @r0
    nop
    tst r9,r9
    mova s_orig_on,r0
    bt 4f
    mova s_orig_off,r0
4:  mov r0,r7
    mov #0,r4
    mov #0,r5
    add #96,r5
    add #96,r5              ! y = 0xC0
    mov #125,r6
    add r6,r6               ! 250
    mov.l k_draw,r0
    jsr @r0
    nop
    mov.l k_color,r0
    mov.l k_white,r4
    tst r9,r9
    bt 7f
    mov.l k_gold,r4
7:  jsr @r0
    nop
    tst r9,r9
    mova s_omk_off,r0
    bt 5f
    mova s_omk_on,r0
5:  mov r0,r7
    mov #0,r4
    mov #102,r5
    add #102,r5             ! y = 0xCC
    mov #125,r6
    add r6,r6
    mov.l k_draw,r0
    jsr @r0
    nop
    mov.l k_color,r0
    jsr @r0
    mov.l k_white,r4
9:  lds.l @r15+,pr
    mov.l @r15+,r9
    rts
    mov.l @r15+,r8
    .align 2
k_color:  .long 0x0c05bf54
k_white:  .long 0x00808080
k_gold:   .long 0x00806810
k_orig:   .long 0x0c092a70
k_var:    .long 0x0c050f00
k_frame:  .long 0x0c461d84
k_credit: .long 0x0c05eca0
k_input:  .long 0x0c05b80f
k_draw:   .long 0x0c05bf7c
    .align 2
s_orig_on:  .asciz "      > ORIGINAL ARCADE      "
    .align 2
s_orig_off: .asciz "        ORIGINAL ARCADE      "
    .align 2
s_omk_on:   .asciz "      > OMAKE PLUS           "
    .align 2
s_omk_off:  .asciz "        OMAKE PLUS           "
