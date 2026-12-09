.intel_syntax noprefix
.global _start

.section .text
_start:
    mov eax, 228
    mov edi, 1
    lea rsi, [rip + start_time]
    syscall
    mov r15d, eax
    mov eax, DWORD PTR [rsp]
    and eax, 1
    xor r12d, r12d

.macro gate number
gate_\number:
    test eax, eax
    jz blue_\number
amber_\number:
    mov BYTE PTR [rip + route_bytes + \number - 1], 1 << (\number - 1)
    add r12d, 20
    jmp done_\number
blue_\number:
    nop
done_\number:
.endm

branch_bytes:
    gate 1
    gate 2
    gate 3
    gate 4
branch_end:
    mov eax, 228
    mov edi, 1
    lea rsi, [rip + end_time]
    syscall
    or r15d, eax
    lea rsi, [rip + branch_bytes]
    lea rdi, [rip + branch_end]
    xor eax, eax
    call sum_bytes
    lea rsi, [rip + route_bytes]
    lea rdi, [rip + route_bytes + 4]
    call sum_bytes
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

    mov eax, 1
    mov edi, 2
    lea rsi, [rip + ghost_label]
    mov edx, ghost_label_end - ghost_label
    syscall
    mov eax, r12d
    call print_decimal

    test r15d, r15d
    jne clock_unavailable
    mov r8, QWORD PTR [rip + end_time]
    sub r8, QWORD PTR [rip + start_time]
    imul r8, r8, 1000000000
    add r8, QWORD PTR [rip + end_time + 8]
    sub r8, QWORD PTR [rip + start_time + 8]
    mov eax, 1
    mov edi, 2
    lea rsi, [rip + clock_label]
    mov edx, clock_label_end - clock_label
    syscall
    mov rax, r8
    xor edx, edx
    mov ecx, 1000
    div rcx
    call print_decimal
    lea rsi, [rip + clock_unit]
    mov edx, clock_unit_end - clock_unit
    jmp print_tail

clock_unavailable:
    lea rsi, [rip + clock_missing]
    mov edx, clock_missing_end - clock_missing
print_tail:
    mov eax, 1
    mov edi, 2
    syscall
    xor edi, edi
    mov eax, 60
    syscall

sum_bytes:
    movzx edx, BYTE PTR [rsi]
    add eax, edx
    inc rsi
    cmp rsi, rdi
    jb sum_bytes
    ret

print_decimal:
    lea rsi, [rip + digits_end]
    mov r8, rsi
    mov ecx, 10
decimal_digit:
    xor edx, edx
    div rcx
    add dl, '0'
    dec rsi
    mov BYTE PTR [rsi], dl
    test rax, rax
    jne decimal_digit
    sub r8, rsi
    mov rdx, r8
    mov eax, 1
    mov edi, 2
    syscall
    ret

.section .rodata
hex:
    .ascii "0123456789abcdef"
ghost_label:
    .ascii "Ghost: "
ghost_label_end:
clock_label:
    .ascii " ms | Stopwatch: "
clock_label_end:
clock_unit:
    .ascii " us\n"
clock_unit_end:
clock_missing:
    .ascii " ms | Stopwatch: unavailable\n"
clock_missing_end:

.section .data
output:
    .ascii "00000000\n"

.section .bss
.balign 8
route_bytes:
    .skip 4
.balign 8
start_time:
    .skip 16
end_time:
    .skip 16
digits:
    .skip 20
digits_end:

.section .note.GNU-stack,"",@progbits
