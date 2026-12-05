! Resets the Omake Plus bullet count (see cancel.s) as kakusei's own count resets:
! on entering kakusei and on death. Loaded at ROM 0x50700, run at 0x80050700.
! state, 0x20 bytes per player: +0 gauge, +4 count
    .global frame, death
    .align 2
frame:                       ! wraps the bullet manager, which runs every frame
    sts.l pr,@-r15
    mov.l k_manager,r0
    jsr @r0
    nop
    mov.l r0,@-r15
    mov.l k_state,r1
    mov #2,r2
1:  mov.l @r1,r3
    tst r3,r3
    bt 2f
    mov.w w_gplayer,r0
    mov.l @(r0,r3),r3
    tst r3,r3
    bt 2f
    mov.w w_kakusei,r0
    mov.b @(r0,r3),r0
    tst r0,r0
    bt 2f
    mov #0,r0
    mov.l r0,@(4,r1)
2:  dt r2
    bf.s 1b
    add #32,r1
    mov.l @r15+,r0
    lds.l @r15+,pr
    rts
    nop
    .align 2
death:                       ! wraps the death routine (r4 gauge)
    mov.l k_state,r1
    mov.l k_p1,r0
    cmp/eq r0,r4
    bt 3f
    add #32,r1
3:  mov #0,r0
    mov.l r0,@(4,r1)
    mov.l k_death,r0
    jmp @r0
    nop
w_gplayer: .word 0xc4
w_kakusei: .word 0x140
    .align 2
k_manager: .long 0x0c06ee30
k_state:   .long 0x0c050c00
k_p1:      .long 0x0c37d6fc
k_death:   .long 0x0c068450
