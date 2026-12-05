! Omake Plus: our x100 (owner tag 0xFFFE) keeps the size of x50-x99. The game's number draw
! routine jumps here from 0x0C0704C8 (r10 = number, r12 = node, r2 = 99, r8 = 500).
! Kakusei's own numbers keep the large style. Loaded at ROM 0x50980, run at 0x80050980.
    cmp/gt r2,r10
    bf 1f
    mov #124,r0
    mov.w @(r0,r12),r0
    cmp/eq #-2,r0
    bt 1f
    mov.l k_space,r9
    mov.w w_glyph,r1
    mov.l r9,@(24,r14)
    mov.l r1,@(8,r14)
1:  mov.l k_back,r0
    jmp @r0
    cmp/eq r8,r10
w_glyph: .word 0x30a5
    .align 2
k_space: .long 0x000e0000
k_back:  .long 0x0c0704d8
