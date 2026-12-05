! Omake Plus, kakusei off: a destroyed enemy turns bullets near it into gold gems, cascading.
! Loaded at ROM 0x50400, run at 0x80050400. The game's enemy destroy routine (0x0C07AB60)
! jumps here; r4 = enemy, r5 = player info, r6 = x, r7 = y (16.16 pixels).
    .equ R_KILL, 48          ! radius around the destroyed enemy, pixels
    .equ R_CHAIN, 24         ! radius around a cancelled bullet
    .equ BASE, 40            ! points per cancelled bullet, times the running count (as kakusei)
    .equ COUNT_MAX, 100      ! kakusei's own limit
    .equ SHOW, 20            ! frames the "x" number holds before it fades
    .equ CHAIN_MAX, 64       ! only the first CHAIN_MAX cancelled bullets spread (max 127)
entry:
    mov.l k_mode,r0
    mov.l @r0,r0
    cmp/eq #1,r0
    bf orig
    mov.l r4,@-r15
    mov.l r5,@-r15
    mov.l r6,@-r15
    mov.l r7,@-r15
    mov.l r8,@-r15
    mov.l r9,@-r15
    mov.l r10,@-r15
    mov.l r11,@-r15
    mov.l r12,@-r15
    mov.l r13,@-r15
    mov.l r14,@-r15
    sts.l pr,@-r15
    mov.w w_player,r0
    mov.l @(r0,r4),r1
    tst r1,r1
    bt done
    mov.w w_kakusei,r0
    mov.b @(r0,r1),r2
    tst r2,r2
    bf done                  ! kakusei: the game does its own cancel
    mov.l k_mgr,r0
    mov.l @r0,r1
    tst r1,r1
    bt done
    mov.l k_head,r0
    mov.l @(r0,r1),r12       ! r12 = first bullet
    mov.w w_queue,r0
    sub r0,r15
    mov r15,r8               ! r8 = queue
    mov #0,r9                ! r9 = queued
    mov #0,r10               ! r10 = marked
    swap.w r6,r4
    exts.w r4,r4
    swap.w r7,r5
    exts.w r5,r5
    mov #R_KILL,r11
    bsr scan
    mul.l r11,r11
    mov #0,r14
chain:
    cmp/ge r9,r14
    bt convert
    mov r14,r0
    shll2 r0
    mov.l @(r0,r8),r1
    mov.w @(20,r1),r0
    mov r0,r4
    mov.w @(24,r1),r0
    mov r0,r5
    mov #R_CHAIN,r11
    bsr scan
    mul.l r11,r11
    bra chain
    add #1,r14
convert:                     ! turn every marked bullet into a gold gem
    mov.w w_queue,r0
    add r0,r15
    tst r10,r10
    bt done
    mov.l @(40,r15),r1       ! saved r5
    mov.l @(4,r1),r9         ! the player's score and gauge block
    mov #124,r0
    mov.l @(r0,r9),r11       ! the player's gold gem item type
    mov.l k_state,r10        ! +0 gauge, +4 bullet count (bscore.s resets it)
    mov.l k_p1,r0
    cmp/eq r0,r9
    bt 1f
    add #32,r10
1:  mov.l r9,@r10
    mov.l @(16,r9),r0        ! score 0 = new game
    tst r0,r0
    bf 2f
    mov.l r0,@(4,r10)
2:
    mov r12,r8
cloop:
    tst r8,r8
    bt done
    mov.b @(8,r8),r0
    cmp/eq #1,r0
    bt clive
    cmp/eq #2,r0
    bf cnext
clive:
    mov.w w_owner,r0
    mov.w @(r0,r8),r2
    mov.w w_tag,r3
    cmp/eq r3,r2
    bf cnext
    mov.w w_sprite,r0
    mov.l @(r0,r8),r4
    mov.l k_free,r0
    jsr @r0                  ! free the bullet's sprite, as the game's own clear does
    nop
    ! state 3 with +0x2d set: the game moves it one step, then spawns item +0x2a there
    mov #0,r1
    mov.w w_sprite,r0
    mov.l r1,@(r0,r8)
    mov #64,r0
    mov.w w_full,r2          ! number's opacity
    mov.l r2,@(r0,r8)
    mov.l r1,@(28,r8)        ! stand still, so the number stays on the spot
    mov.l r1,@(32,r8)
    mov #SHOW,r2
    mov.l r2,@(56,r8)
    mov.l @(4,r10),r2        ! count = min(count + 1, COUNT_MAX)
    mov #COUNT_MAX,r0
    cmp/ge r0,r2
    bt 3f
    add #1,r2
    mov.l r2,@(4,r10)
3:  mov.l r2,@(52,r8)        ! the number shown
    mov #COUNT_MAX,r0
    cmp/eq r0,r2
    bf 4f
    mov #90,r0               ! capped: count.s runs it up to 100
    mov.l r0,@(52,r8)
4:
    mov #68,r0
    mov.l r2,@(r0,r8)
    mov #11,r0
    mov.b r1,@(r0,r8)
    mov #1,r2
    mov.l r2,@(60,r8)
    mov #40,r0
    mov.b r2,@(r0,r8)
    mov #41,r0
    mov.b r2,@(r0,r8)
    mov #45,r0
    mov.b r2,@(r0,r8)
    mov #42,r0
    mov.b r11,@(r0,r8)
    mov.w w_spr0,r0
    mov.w r0,@(12,r8)
    mov.w w_spr1,r0
    mov.w r0,@(14,r8)
    mov.w w_spr2,r0
    mov.w r0,@(16,r8)
    mov #3,r0
    mov.b r0,@(8,r8)
    mov #BASE,r0
    mov.l @(4,r10),r5
    mul.l r0,r5
    sts macl,r5
    mov.l k_score,r0
    jsr @r0                  ! add the points
    mov r9,r4
cnext:
    bra cloop
    mov.l @r8,r8
done:
    lds.l @r15+,pr
    mov.l @r15+,r14
    mov.l @r15+,r13
    mov.l @r15+,r12
    mov.l @r15+,r11
    mov.l @r15+,r10
    mov.l @r15+,r9
    mov.l @r15+,r8
    mov.l @r15+,r7
    mov.l @r15+,r6
    mov.l @r15+,r5
    mov.l @r15+,r4
orig:                        ! the six instructions the jump replaced
    mov.l r8,@-r15
    mov.l r9,@-r15
    mov.l r10,@-r15
    mov r4,r9
    mov.l r11,@-r15
    mov.l k_back,r0
    jmp @r0
    mov r5,r10

! mark every live bullet within r11 pixels of (r4,r5); macl = r11 squared
scan:
    sts macl,r13
    mov r12,r1
next:
    tst r1,r1
    bt out
    mov.b @(8,r1),r0         ! state 1 or 2 = live
    cmp/eq #1,r0
    bt live
    cmp/eq #2,r0
    bf skip
live:
    mov #92,r0
    mov.l @(r0,r1),r0
    cmp/eq #-1,r0
    bt skip
    mov.w w_owner,r0
    mov.w @(r0,r1),r2
    mov.w w_tag,r3
    cmp/eq r3,r2
    bt skip                  ! already marked
    mov.w @(20,r1),r0
    sub r4,r0
    cmp/gt r11,r0
    bt skip
    neg r11,r2
    cmp/ge r2,r0
    bf skip
    mul.l r0,r0
    mov.w @(24,r1),r0
    sts macl,r7
    sub r5,r0
    cmp/gt r11,r0
    bt skip
    cmp/ge r2,r0
    bf skip
    mul.l r0,r0
    sts macl,r2
    add r7,r2
    cmp/gt r13,r2
    bt skip
    mov.w w_owner,r0
    mov.w r3,@(r0,r1)
    add #1,r10
    mov #CHAIN_MAX,r0
    cmp/ge r0,r9
    bt skip
    mov r9,r0
    shll2 r0
    mov.l r1,@(r0,r8)
    add #1,r9
skip:
    bra next
    mov.l @r1,r1
out:
    rts
    nop

w_player:  .word 0x9e0
w_kakusei: .word 0x140
w_owner:   .word 0x7c
w_tag:     .word 0xfffe
w_sprite:  .word 0x8c
w_full:    .word 0x100
w_spr0:    .word 0x0e78
w_spr1:    .word 0x1138
w_spr2:    .word 0x13f8
w_queue:   .word CHAIN_MAX * 4
    .align 2
k_mode:    .long 0x0c050f00
k_mgr:     .long 0x0c259720
k_head:    .long 0x2a300
k_free:    .long 0x0c062f50
k_back:    .long 0x0c07ab6c
k_state:   .long 0x0c050c00
k_p1:      .long 0x0c37d6fc
k_score:   .long 0x0c067dc0
