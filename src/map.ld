ENTRY(ir68_init)
EXTERN(ir68_frame)
SECTIONS {
 . = 0x1000;
 .text : { *(.text*) *(.rodata*) }
 ASSERT(. < 0x10000, "Code trop grand")
 .data : { *(.data*) *(.bss*) *(COMMON) }
 ASSERT(SIZEOF(.data)==0,"Donnees modifiables inattendues")
 /DISCARD/ : { *(.comment*) *(.note*) *(.eh_frame*) }
}
