.intel_syntax noprefix
.global _start

.section .text
_start:
    mov eax, DWORD PTR [rsp]
    dec eax
branch_bytes:
    test eax, eax
    jz error
    jnz error
branch_end:
    lea rsi, [rip + branch_bytes]
    lea rdi, [rip + branch_end]
    xor eax, eax
checksum:
    movzx edx, BYTE PTR [rsi]
    add eax, edx
    inc rsi
    cmp rsi, rdi
    jb checksum

    mov r8d, eax
    lea rsi, [rip + output]
    lea rdi, [rip + hex]
    mov ecx, 8
digit:
    rol r8d, 4
    mov edx, r8d
    and edx, 15
    mov dl, BYTE PTR [rdi + rdx]
    mov BYTE PTR [rsi], dl
    inc rsi
    loop digit

    mov eax, 1
    mov edi, 1
    lea rsi, [rip + output]
    mov edx, 9
    syscall
    xor edi, edi
    jmp exit

error:
    mov edi, 1
exit:
    mov eax, 60
    syscall

.section .rodata
hex:
    .ascii "0123456789abcdef"

.section .data
output:
    .ascii "00000000\n"

.section .note.GNU-stack,"",@progbits
