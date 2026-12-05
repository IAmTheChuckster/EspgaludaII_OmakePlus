! Omake Plus: enemy bullets near player 1's ship move at half speed.
! Loaded at ROM 0x50800, run at 0x80050800. +0 of k_var: the bullet's own update routine.
    .global gettype
    .equ RADIUS, 32          ! px from the ship

    .align 2
gettype:                     ! r4 bullet type; returns the update routine to call
    sts.l pr,@-r15
    mov.l k_gettype,r0
    jsr @r0
    nop
    mov.l k_mode,r1
    mov.l @r1,r1
    mov r0,r2
    mov r1,r0
    cmp/eq #1,r0
    bf.s 7f
    mov r2,r0
    mov.l k_var,r1
    mov.l r0,@r1
    mov.l k_wrap,r0
7:  lds.l @r15+,pr
    rts
    nop

    .align 2
wrap:                        ! r4 bullet: run its update, then keep half the movement
    mov.l r8,@-r15
    mov.l r9,@-r15
    mov.l r10,@-r15
    sts.l pr,@-r15
    mov r4,r8
    mov.l @(20,r8),r9
    mov.l @(24,r8),r10
    mov.l k_var,r1
    mov.l @r1,r0
    jsr @r0
    nop
    tst r0,r0
    bt 9f
    mov.l k_p1,r1
    mov.l @(48,r1),r2        ! ship x, y (16.16)
    mov.l @(52,r1),r3
    sub r9,r2
    sub r10,r3
    shlr16 r2
    exts.w r2,r2
    shlr16 r3
    exts.w r3,r3
    mov #RADIUS,r4
    cmp/gt r4,r2
    bt 9f
    cmp/gt r4,r3
    bt 9f
    neg r4,r5
    cmp/ge r5,r2
    bf 9f
    cmp/ge r5,r3
    bf 9f
    mul.l r2,r2
    sts macl,r2
    mul.l r3,r3
    sts macl,r3
    add r3,r2
    mul.l r4,r4
    sts macl,r4
    cmp/gt r4,r2
    bt 9f
    mov.l @(20,r8),r2
    sub r9,r2
    shar r2
    add r9,r2
    mov.l r2,@(20,r8)
    mov.l @(24,r8),r2
    sub r10,r2
    shar r2
    add r10,r2
    mov.l r2,@(24,r8)
9:  lds.l @r15+,pr
    mov.l @r15+,r10
    mov.l @r15+,r9
    rts
    mov.l @r15+,r8

    .align 2
k_gettype: .long 0x0c070bc0
k_mode:    .long 0x0c050f00
k_var:     .long 0x0c050c80
k_p1:      .long 0x0c37d6fc
k_wrap:    .long 0x80050800 + (wrap - gettype)
