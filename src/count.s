! Omake Plus: a capped "x100" counts up from x90 (one step per frame). Loaded at ROM 0x50900,
! run at 0x80050900. Wraps bscore.s's per-frame routine; only the drawn number (+0x34) changes.
! cancel.s starts it at 90; +0x44 keeps the real 100, +0x38 is the frames left (20 down to 0).
    .align 2
frame:
    sts.l pr,@-r15
    mov.l k_frame,r0
    jsr @r0
    nop
    mov.l r0,@-r15
    mov.l k_mgr,r0
    mov.l @r0,r1
    tst r1,r1
    bt out
    mov.l k_head,r0
    mov.l @(r0,r1),r1
next:
    tst r1,r1
    bt out
    mov.b @(8,r1),r0
    cmp/eq #3,r0
    bf skip
    mov.w w_owner,r0
    mov.w @(r0,r1),r2
    mov.w w_tag,r3
    cmp/eq r3,r2
    bf skip
    mov #68,r0
    mov.l @(r0,r1),r2
    mov #100,r3
    cmp/eq r3,r2
    bf skip
    mov.l @(56,r1),r0        ! shown = 100 - clamp(left - 10, 0, 10)
    add #-10,r0
    cmp/pl r0
    bt 1f
    mov #0,r0
1:  sub r0,r2
    mov.l r2,@(52,r1)
skip:
    bra next
    mov.l @r1,r1
out:
    mov.l @r15+,r0
    lds.l @r15+,pr
    rts
    nop
w_owner:  .word 0x7c
w_tag:    .word 0xfffe
    .align 2
k_frame:  .long 0x80050700
k_mgr:    .long 0x0c259720
k_head:   .long 0x2a300
