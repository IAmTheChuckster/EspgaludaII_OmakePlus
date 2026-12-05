! Omake Plus hooks. Each entry falls back to the game's routine in Original Arcade.
! entry 0 (+0): green gem pickup -> +10 shield, then the normal green gem add
pickup:
    mov.l k_mode,r0
    mov.l @r0,r0
    tst r0,r0
    bt 1f
    mov.l r4,@-r15
    mov.l r5,@-r15
    mov.l r14,@-r15
    sts.l pr,@-r15
    mov.l k_shield,r0
    jsr @r0
    mov #10,r5
    lds.l @r15+,pr
    mov.l @r15+,r14
    mov.l @r15+,r5
    mov.l @r15+,r4
1:  mov.l k_green,r0
    jmp @r0
    nop
! entry 1: green gem loss after leaving kakusei -> skipped
    .align 5
exitloss:
    mov.l k_mode,r0
    mov.l @r0,r0
    tst r0,r0
    bf 2f
    mov.l k_sub,r0
    jmp @r0
    nop
2:  rts
    mov #1,r0
! entry 2: gold gem add, limit 9999
    .align 5
gold:
    mov.l k_mode,r0
    mov.l @r0,r0
    tst r0,r0
    bf 3f
    mov.l k_gold,r0
    jmp @r0
    nop
3:  mov r4,r1
    add #116,r1
    mov.w @r1,r2
    add r6,r2
    mov.w k_max,r3
    cmp/gt r3,r2
    bf 4f
    mov r3,r2
4:  mov.w r2,@r1
    rts
    mov #1,r0
k_max:    .word 9999
    .align 2
k_mode:   .long 0x0c050f00
k_shield: .long 0x0c068de0
k_green:  .long 0x0c068bd0
k_sub:    .long 0x0c068c00
k_gold:   .long 0x0c068c60
