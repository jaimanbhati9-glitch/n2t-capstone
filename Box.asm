// Box.asm
// Roll No: 2501010267 | K = 67
// Draws a 64-pixel wide (4 words), 20-row tall black box starting at row 67
// Base address = SCREEN (16384) + 32 * 67 = 18528

(LOOP)
    @KBD
    D=M
    @SET_BLACK
    D;JNE           // If any key is pressed (KBD != 0), set color to black

    @color
    M=0             // Otherwise, set color to white (0)
    @DRAW_INIT
    0;JMP

(SET_BLACK)
    @color
    M=-1            // -1 in 16-bit two's complement = 1111111111111111 (all black)

(DRAW_INIT)
    @18528          // Starting address: 16384 + (32 * 67)
    D=A
    @addr
    M=D

    @20             // Height: 20 rows
    D=A
    @rows
    M=D

(ROW_LOOP)
    @rows
    D=M
    @LOOP
    D;JEQ           // If rows == 0, box is complete; return to polling keyboard

    // Load current color into D
    @color
    D=M

    // Word 0 (pixels 0..15)
    @addr
    A=M
    M=D

    // Word 1 (pixels 16..31)
    @addr
    A=M+1
    M=D

    // Word 2 (pixels 32..47)
    @addr
    A=M+1
    A=A+1
    M=D

    // Word 3 (pixels 48..63)
    @addr
    A=M+1
    A=A+1
    A=A+1
    M=D

    // Advance addr by 32 words to move directly down 1 row
    @32
    D=A
    @addr
    M=D+M

    // Decrement row counter
    @rows
    M=M-1

    @ROW_LOOP
    0;JMP
