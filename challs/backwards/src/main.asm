.intel_syntax noprefix
.section .text
.global _start
.global second_entry

.macro print_and_exit
    mov byte ptr [rsp + 6], 10
    mov eax, 1
    mov edi, 1
    mov rsi, rsp
    mov edx, 7
    syscall
    mov eax, 60
    xor edi, edi
    syscall
.endm

_start:
    sub rsp, 8
    mov dword ptr [rsp], 0x6d726f6e
    mov word ptr [rsp + 4], 0x6c61
    print_and_exit

    # Unreachable data. The trailing E8 makes a blind linear sweep
    # interpret some of the next routine's opening bytes as a call offset.
    .byte 0x0f, 0x04, 0x62, 0x90, 0xe8

second_entry:
    sub rsp, 8
    mov eax, 0x297
    .macro letter index, delta
        imul eax, eax, 13
        add eax, \delta
        mov byte ptr [rsp + \index], al
    .endm
    letter 0, 201
    letter 1, 129
    letter 2, 64
    letter 3, 118
    letter 4, 110
    letter 5, 127
    print_and_exit

.section .note.GNU-stack,"",@progbits
