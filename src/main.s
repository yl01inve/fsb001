; fsb001 - 《封神榜 伏魔三太子》 NROM demake (mapper 0, 32K PRG + 8K CHR).
; Copyright (C) 2026 fsb001 team (deepseek + glm + muse). GPL-3.0-only.
; Top-down RPG: Nezha -> 陳塘關 -> 東海 -> 東海龍宮(boss 敖丙) -> LEVEL CLEARED.
; No mapper, no extra chips, no cart RAM. Deterministic LFSR for reproducible play.
.macpack longbranch
.include "charmap.inc"

BTN_A=$80
BTN_B=$40
BTN_SEL=$20
BTN_START=$10
BTN_UP=$08
BTN_DOWN=$04
BTN_LEFT=$02
BTN_RIGHT=$01

ST_TITLE=0
ST_FIELD=1
ST_DIALOG=2
ST_MENU=3
ST_BATTLE=5
ST_CLEAR=6
ST_OVER=7

BS_CHOOSE=0
BS_HMSG=1
BS_EMSG=2
BS_WIN=3
BS_LOSE=4
BS_DONE=5

F_LIJING=1
F_QUAN=2
F_BOSS4=4
F_BOSS6=8

BT=2                 ; per-frame movement step (px)

.segment "HEADER"
  ; iNES: PRG=2 (32K), CHR=0 (=> 8K CHR-RAM, streamed from PRG at runtime), mapper 0
  .byte $4E,$45,$53,$1A,2,0,0,0

.segment "RODATA"
  .align 256
chr_base:
  .incbin "chr.bin"          ; base CHR tiles, uploaded to CHR-RAM at boot

.segment "ZEROPAGE"
frame:      .res 1
nmi_ready:  .res 1
ppumask_v:  .res 1
ppuctrl_v:  .res 1
sptr:       .res 2
ptr:        .res 2
ptr2:       .res 2
tmp:        .res 12
pad:        .res 1
padprev:    .res 1
padnew:     .res 1
gstate:     .res 1
area:       .res 1
px:         .res 1
py:         .res 1
pdir:       .res 1
pfr:        .res 1
panim:      .res 1
hpval:        .res 1
hpmax:     .res 1
pmp:        .res 1
pmpmax:     .res 1
plv:        .res 1
pexp:       .res 1
pnexp:      .res 1
pgold:      .res 1
pitems:     .res 1
pdefn:      .res 1
patkn:      .res 1
flags:      .res 1
rngs:       .res 1
btype:      .res 1
behp:       .res 1
behpmax:    .res 1
beatk:      .res 1
bedef:      .res 1
bexp:       .res 1
bgold:      .res 1
bsub:       .res 1
bsel:       .res 1
btimer:     .res 1
beidx:      .res 1
lbsp:       .res 1
dflag:      .res 1
dset:       .res 1
wco:        .res 1
wro:        .res 1
cachem:     .res 1
cpu:        .res 1
cpidx:      .res 1
cptmr:      .res 1
osc:        .res 1
cc:         .res 1
cr:         .res 1
mstart:     .res 1
autotog:    .res 1
wsx:        .res 1
wsy:        .res 1
gbase:      .res 1
fn:         .res 1
usrc:       .res 2
utl:        .res 1
udst:       .res 1
uslot:      .res 1
ugid:       .res 1
ub:         .res 1

.segment "BSS"
nt:    .res 960
at:    .res 64
en_e:  .res 8
en_x:  .res 8
en_y:  .res 8
en_t:  .res 8
np_x:  .res 4
np_y:  .res 4
np_k:  .res 4
en_num: .res 1
np_num: .res 1

.segment "CODE"
reset:
  sei
  cld
  ldx #$40
  stx $4017
  ldx #$FF
  txs
  inx
  stx $2000
  stx $2001
  stx $4010
  bit $2002
: bit $2002
  bpl :-
  lda #0
  ldx #0
: sta $000,x
  sta $0100,x
  sta $0300,x
  sta $0400,x
  sta $0500,x
  sta $0600,x
  sta $0700,x
  inx
  bne :-
  bit $2002
  lda #%10010000
  sta ppuctrl_v
  lda #%00011110
  sta ppumask_v
  jsr clear_oam
  jsr load_palettes
  jsr load_chr
  lda #$A7
  sta rngs
  lda #0
  sta cpu
  jsr build_title
  jsr blit_full
  lda ppumask_v
  sta $2001
  jmp main_loop

main_loop:
: lda nmi_ready
  bne :-
  jsr read_pads
  lda cpu
  beq @human
  jsr cpu_think
  jmp @go
@human:
  lda padprev
  eor #$FF
  and pad
  sta padnew
@go:
  jsr update_state
  jsr build_oam
  lda #1
  sta nmi_ready
  jmp main_loop

; ------------------------------------------------------------ NMI / IRQ
nmi:
  pha
  txa
  pha
  tya
  pha
  lda nmi_ready
  beq @d
  lda #0
  sta $2003
  lda #>$0200
  sta $4014
  lda #0
  sta $2005
  sta $2005
  lda ppuctrl_v
  sta $2000
  lda ppumask_v
  sta $2001
  lda #0
  sta nmi_ready
@d:
  inc frame
  pla
  tay
  pla
  tax
  pla
irq:
  rti

clear_oam:
  lda #$F8
  ldx #0
: sta $0200,x
  inx
  bne :-
  rts

read_pads:
  lda pad
  sta padprev
  lda #1
  sta $4016
  lda #0
  sta $4016
  lda #0
  sta tmp+3
  ldx #8
@l:
  lda $4016
  lsr a
  rol tmp+3
  dex
  bne @l
  lda tmp+3
  sta pad
  rts

load_palettes:
  bit $2002
  lda #$3F
  sta $2006
  lda #$00
  sta $2006
  ldx #0
: lda pals,x
  sta $2007
  inx
  cpx #32
  bne :-
  rts

; upload the base CHR tiles (8KB) from PRG into CHR-RAM ($0000-$1FFF)
load_chr:
  bit $2002
  lda #$00
  sta $2006
  sta $2006
  lda #<chr_base
  sta ptr
  lda #>chr_base
  sta ptr+1
  ldx #32                ; 32 pages of 256 bytes
  ldy #0
@pg:
: lda (ptr),y
  sta $2007
  iny
  bne :-
  inc ptr+1
  dex
  bne @pg
  rts

pals:
  .byte $0F,$1A,$2A,$30, $0F,$07,$17,$30, $0F,$01,$11,$30, $0F,$00,$10,$30
  .byte $0F,$0F,$36,$16, $0F,$0A,$1A,$30, $0F,$07,$36,$30, $0F,$0C,$2C,$30

; ------------------------------------------------------------ plot / print
; plot: A = tile value, wco = col, wro = row
plot:
  pha
  lda wro
  lsr a
  lsr a
  lsr a
  sta ptr+1
  lda wro
  asl a
  asl a
  asl a
  asl a
  asl a
  sta ptr
  clc
  lda ptr
  adc wco
  sta ptr
  lda ptr+1
  adc #0
  sta ptr+1
  clc
  lda #<nt
  adc ptr
  sta ptr2
  lda #>nt
  adc ptr+1
  sta ptr2+1
  pla
  ldy #0
  sta (ptr2),y
  rts

; print_num: A = value (0..255) -> 3 digits at wco/wro
print_num:
  sta cachem
  lda #100
  sta cr
  jsr ndig
  lda #10
  sta cr
  jsr ndig
  lda #1
  sta cr
  jsr ndig
  rts
ndig:
  ldy #0
@l:
  lda cachem
  sec
  sbc cr
  bcc @d
  sta cachem
  iny
  bne @l
@d:
  tya
  tax
  lda ascii_tiles,x
  jsr plot
  inc wco
  rts

; draw_glyph: X = base tile id -> draw 2x2 tiles at wco/wro, advance wco by 2
draw_glyph:
  stx gbase
  lda gbase
  jsr plot
  inc wco
  lda gbase
  clc
  adc #1
  jsr plot
  dec wco
  inc wro
  lda gbase
  clc
  adc #2
  jsr plot
  inc wco
  lda gbase
  clc
  adc #3
  jsr plot
  dec wco
  dec wro
  lda wco
  clc
  adc #2
  sta wco
  rts

; draw_text: sptr -> string blob. mode 0 = UI (resident glyphs), mode 1 = dialog
; (glyph list streamed into the CHR window first). Both consume the mode byte.
draw_text:
  ldy #0
  lda (sptr),y
  inc sptr
  bne :+
  inc sptr+1
: cmp #0
  beq @render
  jsr upload_font
@render:
  jsr print
  rts

; print: sptr -> token stream, wco/wro = start.  token<0x80 ascii tile,
; 0x80-0xBF resident glyph, 0xC0-0xFF streamed window glyph, 0x0A newline.
print:
  lda wco
  sta mstart
@loop:
  ldy #0
  lda (sptr),y
  cmp #$FF
  beq @done
  cmp #$0A
  beq @nl
  cmp #$C0
  bcs @stream
  cmp #$80
  bcs @res
  jsr plot
  inc wco
  jmp @adv
@res:
  sec
  sbc #$80
  asl a
  asl a
  clc
  adc #RES_TILE_BASE
  tax
  jsr draw_glyph
  jmp @adv
@stream:
  sec
  sbc #$C0
  asl a
  asl a
  clc
  adc #FONTBASE
  tax
  jsr draw_glyph
  jmp @adv
@nl:
  inc wro
  lda mstart
  sta wco
@adv:
  inc sptr
  bne @loop
  inc sptr+1
  jmp @loop
@done:
  rts

; upload_font: sptr -> [n, gid...]; expand each mono 32B glyph into the window
; (FONTBASE + slot*4, 2bpp both planes = mask) and advance sptr past the list.
; Uses dedicated ZP scratch (never the tmp slots used for the battle message
; pointer / cpu waypoints).
upload_font:
  lda #0
  sta $2000
  sta $2001
: bit $2002
  bpl :-
  ldy #0
  lda (sptr),y
  sta fn
  inc sptr
  bne :+
  inc sptr+1
: lda #0
  sta uslot
@slot:
  lda uslot
  cmp fn
  bne :+
  jmp @restore
: ldy uslot
  lda (sptr),y
  sta ugid
  lda #0
  sta usrc+1
  lda ugid
  sta usrc
  asl usrc               ; usrc = gid*32
  rol usrc+1
  asl usrc
  rol usrc+1
  asl usrc
  rol usrc+1
  asl usrc
  rol usrc+1
  asl usrc
  rol usrc+1
  clc
  lda usrc
  adc #<font_glyphs
  sta usrc
  lda usrc+1
  adc #>font_glyphs
  sta usrc+1             ; usrc = font_glyphs + gid*32
  lda uslot
  asl a
  asl a
  clc
  adc #FONTBASE
  sta udst               ; dest base tile
  lda #0
  sta utl
@tile:
  lda udst
  clc
  adc utl
  sta ub
  lsr a
  lsr a
  lsr a
  lsr a
  clc
  adc #$10              ; BG pattern table lives at $1000
  sta $2006
  lda ub
  asl a
  asl a
  asl a
  asl a
  sta $2006
  lda utl
  lsr a
  asl a
  asl a
  asl a
  asl a
  sta ub
  lda utl
  and #1
  clc
  adc ub
  tay
  ldx #8
@row:                  ; plane 0 (8 rows)
  lda (usrc),y
  sta $2007
  iny
  iny
  dex
  bne @row
  tya
  sec
  sbc #16              ; back to the first row of this quadrant
  tay
  ldx #8
@row2:                 ; plane 1 (same 8 rows; mono -> identical)
  lda (usrc),y
  sta $2007
  iny
  iny
  dex
  bne @row2
  inc utl
  lda utl
  cmp #4
  bne @tile
  inc uslot
  jmp @slot
@restore:
  clc
  lda sptr
  adc fn
  sta sptr
  lda sptr+1
  adc #0
  sta sptr+1
  lda ppuctrl_v
  sta $2000
  lda #0
  sta $2005
  sta $2005
  lda ppumask_v
  sta $2001
  rts

; ------------------------------------------------------------ blit
blit_full:
  lda #0
  sta $2000
  lda #0
  sta $2001
  bit $2002
  lda #$20
  sta $2006
  lda #$00
  sta $2006
  ldx #0
: lda nt,x
  sta $2007
  inx
  bne :-
  ldx #0
: lda nt+256,x
  sta $2007
  inx
  bne :-
  ldx #0
: lda nt+512,x
  sta $2007
  inx
  bne :-
  ldx #0
: lda nt+768,x
  sta $2007
  inx
  cpx #192
  bne :-
  lda #$23
  sta $2006
  lda #$C0
  sta $2006
  ldx #0
: lda at,x
  sta $2007
  inx
  cpx #64
  bne :-
  lda #0
  sta $2005
  sta $2005
  lda ppuctrl_v
  sta $2000
  lda ppumask_v
  sta $2001
  rts

; blit_rect: wco=col, wro=row, tmp+2=w, tmp+3=h
blit_rect:
: bit $2002
  bpl :-
  lda #0
  sta $2001
  sta $2000
  bit $2002
  lda #0
  sta tmp+4
@row:
  lda wro
  clc
  adc tmp+4
  sta tmp+5
  lda #0
  sta ptr2+1
  lda tmp+5
  lsr a
  lsr a
  lsr a
  sta ptr2+1
  lda tmp+5
  asl a
  asl a
  asl a
  asl a
  asl a
  sta ptr2
  clc
  lda ptr2
  adc wco
  sta ptr2
  lda ptr2+1
  adc #0
  sta ptr2+1
  lda ptr2+1
  clc
  adc #$20
  sta $2006
  lda ptr2
  sta $2006
  clc
  lda #<nt
  adc ptr2
  sta ptr
  lda #>nt
  adc ptr2+1
  sta ptr+1
  ldy #0
@col:
  lda (ptr),y
  sta $2007
  iny
  cpy tmp+2
  bne @col
  inc tmp+4
  lda tmp+4
  cmp tmp+3
  bcc @row
  lda ppuctrl_v
  sta $2000
  lda #0
  sta $2005
  sta $2005
  lda ppumask_v
  sta $2001
  rts

; ------------------------------------------------------------ nt builders
; ntcell: A=row, X=col -> A = tile at nt[row][col]
ntcell:
  sta tmp+8
  stx tmp+9
  lda tmp+8
  lsr a
  lsr a
  lsr a
  sta ptr+1
  lda tmp+8
  asl a
  asl a
  asl a
  asl a
  asl a
  sta ptr
  clc
  lda ptr
  adc tmp+9
  sta ptr
  lda ptr+1
  adc #0
  sta ptr+1
  clc
  lda #<nt
  adc ptr
  sta ptr2
  lda #>nt
  adc ptr+1
  sta ptr2+1
  ldy #0
  lda (ptr2),y
  rts

qpal:
  jsr ntcell
  tax
  lda tile_pal_id,x
  rts

; build_map_nt: expand the current area's RLE map ([tile,count]... , count 0 = end)
; into the nametable shadow. ptr = source, ptr2 = dest (nt).
build_map_nt:
  ldx area
  lda map_lo,x
  sta ptr
  lda map_hi,x
  sta ptr+1
  lda #<nt
  sta ptr2
  lda #>nt
  sta ptr2+1
@next:
  ldy #0
  lda (ptr),y         ; tile
  sta tmp+8
  inc ptr
  bne :+
  inc ptr+1
: lda (ptr),y         ; count (y stays 0)
  sta tmp+9
  inc ptr
  bne :+
  inc ptr+1
: lda tmp+9
  beq @done
@run:
  dec tmp+9
  lda tmp+8
  ldy #0
  sta (ptr2),y
  inc ptr2
  bne :+
  inc ptr2+1
: lda tmp+9
  bne @run
  jmp @next
@done:
  rts

build_attr:
  lda #0
  sta tmp+7
@i:
  lda tmp+7
  and #7
  asl a
  asl a
  sta cc
  lda tmp+7
  lsr a
  lsr a
  lsr a
  asl a
  asl a
  sta cr
  lda cr
  ldx cc
  jsr qpal
  sta tmp+6
  lda cr
  ldx cc
  inx
  inx
  jsr qpal
  asl a
  asl a
  ora tmp+6
  sta tmp+6
  lda cr
  clc
  adc #2
  ldx cc
  jsr qpal
  asl a
  asl a
  asl a
  asl a
  ora tmp+6
  sta tmp+6
  lda cr
  clc
  adc #2
  ldx cc
  inx
  inx
  jsr qpal
  asl a
  asl a
  asl a
  asl a
  asl a
  asl a
  ora tmp+6
  ldx tmp+7
  sta at,x
  inc tmp+7
  lda tmp+7
  cmp #64
  bcc @i
  rts

; ------------------------------------------------------------ area / objects
load_area:
  sta area
  ldx area
  lda spawn_x,x
  sta px
  lda spawn_y,x
  sta py
  lda #2
  sta pdir
  lda #0
  sta pfr
  sta en_num
  sta np_num
  ; enemies
  ldx #0
  ldy #0
@en:
  cpy #(enemy_n*4)
  bcs @en_done
  lda enemy_data,y
  cmp area
  bne @en_next
  lda enemy_data+1,y
  sta en_x,x
  lda enemy_data+2,y
  sta en_y,x
  lda enemy_data+3,y
  sta en_t,x
  lda #1
  sta en_e,x
  inx
@en_next:
  iny
  iny
  iny
  iny
  jmp @en
@en_done:
  stx en_num
  ; npcs
  ldx #0
  ldy #0
@np:
  cpy #(npc_n*4)
  bcs @np_done
  lda npc_data,y
  cmp area
  bne @np_next
  lda npc_data+1,y
  sta np_x,x
  lda npc_data+2,y
  sta np_y,x
  lda npc_data+3,y
  sta np_k,x
  inx
@np_next:
  iny
  iny
  iny
  iny
  jmp @np
@np_done:
  stx np_num
  jsr build_map_nt
  jsr build_attr
  jsr draw_status_static
  jsr update_status
  jsr blit_full
  rts



; ------------------------------------------------------------ status bar
draw_status_static:
  ; separator row 24 = T_WT across
  lda #24
  sta wro
  lda #0
  sta wco
: lda #T_WT
  jsr plot
  inc wco
  lda wco
  cmp #32
  bcc :-
  ; labels
  lda #25
  sta wro
  lda #1
  sta wco
  lda #<str_lbl_hp
  sta sptr
  lda #>str_lbl_hp
  sta sptr+1
  jsr draw_text
  lda #25
  sta wro
  lda #8
  sta wco
  lda #<str_lbl_mp
  sta sptr
  lda #>str_lbl_mp
  sta sptr+1
  jsr draw_text
  lda #26
  sta wro
  lda #1
  sta wco
  lda #<str_lbl_lv
  sta sptr
  lda #>str_lbl_lv
  sta sptr+1
  jsr draw_text
  lda #26
  sta wro
  lda #8
  sta wco
  lda #<str_lbl_g
  sta sptr
  lda #>str_lbl_g
  sta sptr+1
  jsr draw_text
  rts


update_status:
  lda #25
  sta wro
  lda #3
  sta wco
  lda hpval
  jsr print_num
  lda #25
  sta wro
  lda #10
  sta wco
  lda pmp
  jsr print_num
  lda #26
  sta wro
  lda #3
  sta wco
  lda plv
  jsr print_num
  lda #26
  sta wro
  lda #10
  sta wco
  lda pgold
  jsr print_num
  ; blit rows 25..26 cols 3..12
  lda #3
  sta wco
  lda #25
  sta wro
  lda #10
  sta tmp+2
  lda #2
  sta tmp+3
  jsr blit_rect
  rts

; ------------------------------------------------------------ window helpers
clear_window:
  ; fill rows 18..22 cols 1..30 with BLANK
  lda #18
  sta wro
@row:
  lda #1
  sta wco
@col:
  lda #BLANK
  jsr plot
  inc wco
  lda wco
  cmp #31
  bcc @col
  inc wro
  lda wro
  cmp #23
  bcc @row
  rts

blit_window:
  lda #1
  sta wco
  lda #18
  sta wro
  lda #30
  sta tmp+2
  lda #5
  sta tmp+3
  jmp blit_rect

; ------------------------------------------------------------ collision
solid_at:
  ; cc=col, cr=row -> A=1 solid else 0 ; Z from result cmp
  lda cr
  cmp #24
  bcs @solid
  lda cc
  cmp #32
  bcs @solid
  lda cr
  ldx cc
  jsr ntcell
  tax
  lda tile_solid_id,x
  cmp #0
  rts
@solid:
  lda #1
  rts

; box_solid: test the 16x16 box with top-left at (tmp+0,tmp+1)
box_solid:
  lda tmp+1
  lsr a
  lsr a
  lsr a
  sta cr
  lda tmp+0
  lsr a
  lsr a
  lsr a
  sta cc
  jsr solid_at
  bne @yes
  ; right col
  clc
  lda tmp+0
  adc #15
  lsr a
  lsr a
  lsr a
  sta cc
  jsr solid_at
  bne @yes
  ; bottom row
  clc
  lda tmp+1
  adc #15
  lsr a
  lsr a
  lsr a
  sta cr
  jsr solid_at
  bne @yes
  ; bottom-right
  clc
  lda tmp+0
  adc #15
  lsr a
  lsr a
  lsr a
  sta cc
  jsr solid_at
  bne @yes
  lda #0
  rts
@yes:
  lda #1
  rts

; ------------------------------------------------------------ state machine
update_state:
  lda padnew
  and #BTN_SEL
  beq @nosel
  lda gstate
  cmp #ST_FIELD
  bne @nosel
  lda cpu
  eor #1
  sta cpu
  lda #0
  sta cpidx
  jsr draw_auto
@nosel:
  lda gstate
  cmp #ST_TITLE
  bne :+
  jmp st_title
: cmp #ST_FIELD
  bne :+
  jmp st_field
: cmp #ST_DIALOG
  bne :+
  jmp st_dialog
: cmp #ST_MENU
  bne :+
  jmp st_menu
: cmp #ST_BATTLE
  bne :+
  jmp st_battle
: cmp #ST_CLEAR
  bne :+
  jmp st_clear
: cmp #ST_OVER
  bne :+
  jmp st_over
: rts

; ------------------------------------------------------------ TITLE
build_title:
  ; fill nt with BLANK
  ldx #0
  lda #BLANK
: sta nt,x
  inx
  bne :-
  ldx #0
: sta nt+256,x
  inx
  bne :-
  ldx #0
: sta nt+512,x
  inx
  bne :-
  ldx #0
: sta nt+768,x
  inx
  cpx #192
  bne :-
  ; clouds near top
  lda #2
  sta wro
  lda #3
  sta wco
: lda #T_CLOUD
  jsr plot
  inc wco
  lda wco
  cmp #9
  bcc :-
  lda #3
  sta wro
  lda #22
  sta wco
: lda #T_CLOUD
  jsr plot
  inc wco
  lda wco
  cmp #29
  bcc :-
  ; 封神榜 / 伏魔三太子 as ONE streamed string (a single window load)
  lda #6
  sta wro
  lda #12
  sta wco
  lda #<str_title_banner
  sta sptr
  lda #>str_title_banner
  sta sptr+1
  jsr draw_text
  ; attributes all palette3 (text) - just zero
  ldx #0
  lda #0
: sta at,x
  inx
  cpx #64
  bne :-
  rts

st_title:
  lda padnew
  and #(BTN_START|BTN_A)
  beq :+
  jsr init_game
: rts

init_game:
  lda #0
  sta flags
  lda #30
  sta hpmax
  sta hpval
  lda #12
  sta pmpmax
  sta pmp
  lda #1
  sta plv
  lda #0
  sta pexp
  lda #16
  sta pnexp
  lda #0
  sta pgold
  lda #2
  sta pitems
  jsr recalc_stats
  lda #ST_FIELD
  sta gstate
  lda #0
  sta cpidx
  lda #0
  sta area
  jsr load_area
  jsr draw_auto
  rts

recalc_stats:
  ldx plv
  dex
  lda hero_atk,x
  sta patkn
  lda hero_def,x
  sta pdefn
  rts
hero_atk: .byte 9,12,15,18,22,26
hero_def: .byte 4,6,8,10,12,14
hero_hpmax: .byte 30,40,52,66,82,100
hero_mpmax: .byte 12,18,24,32,40,48
lvl_exp: .byte 16,40,80,140,220,255

draw_auto:
  lda #1
  sta wco
  lda #28
  sta wro
  ; clear row 28 cols1..5
  lda #1
  sta wco
: lda #BLANK
  jsr plot
  inc wco
  lda wco
  cmp #6
  bcc :-
  lda cpu
  beq @done
  lda #1
  sta wco
  lda #28
  sta wro
  lda #<str_auto
  sta sptr
  lda #>str_auto
  sta sptr+1
  jsr draw_text
@done:
  lda #1
  sta wco
  lda #28
  sta wro
  lda #6
  sta tmp+2
  lda #1
  sta tmp+3
  jsr blit_rect
  rts

; ------------------------------------------------------------ FIELD
st_field:
  ; movement
  jsr field_move
  ; warp check
  jsr check_warp
  lda gstate
  cmp #ST_FIELD
  bne @ret
  ; enemy contact
  jsr check_enemy
  lda gstate
  cmp #ST_FIELD
  bne @ret
  ; action
  lda padnew
  and #BTN_A
  beq @noa
  jsr do_action
@noa:
  lda padnew
  and #BTN_START
  beq @ret
  jsr open_menu
@ret:
  rts

field_move:
  lda pad
  and #BTN_UP
  beq @d
  lda #1
  sta pdir
  jsr step_up
  rts
@d:
  lda pad
  and #BTN_DOWN
  beq @l
  lda #0
  sta pdir
  jsr step_down
  rts
@l:
  lda pad
  and #BTN_LEFT
  beq @r
  lda #3
  sta pdir
  jsr step_left
  rts
@r:
  lda pad
  and #BTN_RIGHT
  beq @n
  lda #2
  sta pdir
  jsr step_right
  rts
@n:
  rts

step_up:
  lda py
  sec
  sbc #BT
  bcc @no
  sta tmp+1
  lda px
  sta tmp+0
  jsr box_solid
  bne @no
  lda py
  sec
  sbc #BT
  sta py
  jsr animate
@no:
  rts
step_down:
  clc
  lda py
  adc #BT
  cmp #225
  bcs @no
  sta tmp+1
  lda px
  sta tmp+0
  jsr box_solid
  bne @no
  clc
  lda py
  adc #BT
  sta py
  jsr animate
@no:
  rts
step_left:
  lda px
  sec
  sbc #BT
  bcc @no
  sta tmp+0
  lda py
  sta tmp+1
  jsr box_solid
  bne @no
  lda px
  sec
  sbc #BT
  sta px
  jsr animate
@no:
  rts
step_right:
  clc
  lda px
  adc #BT
  cmp #241
  bcs @no
  sta tmp+0
  lda py
  sta tmp+1
  jsr box_solid
  bne @no
  clc
  lda px
  adc #BT
  sta px
  jsr animate
@no:
  rts

animate:
  inc panim
  lda panim
  and #8
  beq :+
  lda #1
: sta pfr
  rts

check_warp:
  ldx #0
@l:
  cpx #warp_n
  bcc @cont
  jmp @done
@cont:
  jsr warp_off
  clc
  lda #<warp_data
  adc ptr2
  sta ptr
  lda #>warp_data
  adc ptr2+1
  sta ptr+1
  ldy #0
  lda (ptr),y
  cmp area
  beq :+
  jmp @next
: ; overlap test: player box vs warp tile (cx,cy)
  ldy #1
  lda (ptr),y
  asl a
  asl a
  asl a
  sta tmp+2            ; tile x0
  ldy #2
  lda (ptr),y
  asl a
  asl a
  asl a
  sta tmp+3            ; tile y0
  clc
  lda tmp+2
  adc #7
  cmp px
  bcs :+
  jmp @next
: clc
  lda px
  adc #15
  cmp tmp+2
  bcs :+
  jmp @next
: clc
  lda tmp+3
  adc #7
  cmp py
  bcs :+
  jmp @next
: clc
  lda py
  adc #15
  cmp tmp+3
  bcs :+
  jmp @next
:
  ; gate lock: area0 needs 李靖 talked to; bosses' rooms need their boss beaten
  lda area
  cmp #0
  beq @g0
  cmp #4
  beq @g4
  cmp #6
  beq @g6
  jmp @go
@g0:
  lda flags
  and #F_LIJING
  bne @go
  lda #<str_npc_lijing
  sta sptr
  lda #>str_npc_lijing
  sta sptr+1
  jmp @block
@g4:
  lda flags
  and #F_BOSS4
  bne @go
  lda #<str_gate
  sta sptr
  lda #>str_gate
  sta sptr+1
  jmp @block
@g6:
  lda flags
  and #F_BOSS6
  bne @go
  lda #<str_gate
  sta sptr
  lda #>str_gate
  sta sptr+1
@block:
  ; blocked: show hint then push back
  lda #0
  sta dset
  lda #0
  sta dflag
  lda py
  sec
  sbc #8
  sta py
  jsr open_dialog
  rts
@go:
  ldy #3
  lda (ptr),y
  sta tmp+7
  ldy #4
  lda (ptr),y
  sta wsx
  ldy #5
  lda (ptr),y
  sta wsy
  lda #0
  sta cpidx
  lda tmp+7
  jsr load_area
  lda wsx
  sta px
  lda wsy
  sta py
  jsr blit_full
  rts
@next:
  inx
  jmp @l
@done:
  rts

warp_off:
  ; X -> ptr2 = X*6
  txa
  asl a
  sta ptr2       ; x*2
  asl a          ; x*4
  clc
  adc ptr2       ; x*6
  sta ptr2
  lda #0
  sta ptr2+1
  rts

check_enemy:
  ldx #0
@l:
  cpx en_num
  bcs @done
  lda en_e,x
  beq @next
  ; overlap if |px-ex|<14 and |py-ey|<14
  lda px
  sec
  sbc en_x,x
  bcs :+
  eor #$FF
  clc
  adc #1
: cmp #14
  bcs @next
  lda py
  sec
  sbc en_y,x
  bcs :+
  eor #$FF
  clc
  adc #1
: cmp #14
  bcs @next
  ; battle!
  lda en_t,x
  sta btype
  stx beidx
  jsr enter_battle
  rts
@next:
  inx
  jmp @l
@done:
  rts

; ------------------------------------------------------------ action (A)
do_action:
  jsr near_npc
  cmp #$FF
  beq @menu
  ; talk
  tax
  lda np_k,x
  cmp #1
  beq @sage
  cmp #2
  beq @vill
  lda #<str_npc_lijing
  sta sptr
  lda #>str_npc_lijing
  sta sptr+1
  lda #F_LIJING
  sta dset
  jmp @open
@sage:
  lda #<str_npc_sage
  sta sptr
  lda #>str_npc_sage
  sta sptr+1
  lda #F_QUAN
  sta dset
  jmp @open
@vill:
  lda #<str_npc_villager
  sta sptr
  lda #>str_npc_villager
  sta sptr+1
  lda #0
  sta dset
@open:
  lda #0
  sta dflag
  jsr open_dialog
  rts
@menu:
  rts

; near_npc -> A = npc index within 26px (Chebyshev) of player centre, else $FF
near_npc:
  ldx #0
@l:
  cpx np_num
  bcs @none
  ; dx = px - np_x ; dy = py - np_y
  lda px
  sec
  sbc np_x,x
  bcs :+
  eor #$FF
  clc
  adc #1
: cmp #20
  bcs @next
  lda py
  sec
  sbc np_y,x
  bcs :+
  eor #$FF
  clc
  adc #1
: cmp #20
  bcs @next
  txa
  rts
@next:
  inx
  jmp @l
@none:
  lda #$FF
  rts

open_dialog:
  lda #ST_DIALOG
  sta gstate
  jsr clear_window
  lda #19
  sta wro
  lda #2
  sta wco
  jsr draw_text
  jsr blit_window
  jsr sound_noop
  rts

sound_noop:
  rts

st_dialog:
  lda padnew
  and #(BTN_A|BTN_B)
  beq @ret
  ; apply flag
  lda dset
  beq @nof
  ora flags
  sta flags
@nof:
  lda #ST_FIELD
  sta gstate
  ; restore field under window
  jsr clear_window_restore
  jsr blit_window
@ret:
  rts

clear_window_restore:
  ; re-expand the current map and rebuild attributes (map is RLE in ROM)
  jsr build_map_nt
  jsr build_attr
  rts

; ------------------------------------------------------------ MENU
open_menu:
  lda #ST_MENU
  sta gstate
  lda #0
  sta bsel
  jsr draw_menu
  rts

menu_lo: .byte <str_menu0,<str_menu1,<str_menu2,<str_menu3
menu_hi: .byte >str_menu0,>str_menu1,>str_menu2,>str_menu3
menu_row: .byte 18,18,20,20
menu_col: .byte 3,11,3,11

draw_menu:
  jsr clear_window
  ldx #0
@l:
  cpx #4
  bcs @done
  stx tmp+7
  lda menu_row,x
  sta wro
  lda menu_col,x
  sta wco
  lda menu_lo,x
  sta sptr
  lda menu_hi,x
  sta sptr+1
  jsr draw_text
  ldx tmp+7
  inx
  jmp @l
@done:
  jsr draw_cursor
  jsr blit_window
  rts

draw_cursor:
  ldx #0
@c:
  stx tmp+7
  lda menu_row,x
  sta wro
  lda menu_col,x
  sec
  sbc #2
  sta wco
  lda #BLANK
  jsr plot
  ldx tmp+7
  inx
  cpx #4
  bcc @c
  ldx bsel
  lda menu_row,x
  sta wro
  lda menu_col,x
  sec
  sbc #2
  sta wco
  lda ascii_tiles+13
  jsr plot
  rts

st_menu:
  lda padnew
  and #BTN_DOWN
  beq :+
  lda bsel
  clc
  adc #1
  and #3
  sta bsel
  jsr draw_cursor
  jsr blit_window
  rts
: lda padnew
  and #BTN_UP
  beq :+
  lda bsel
  sec
  sbc #1
  and #3
  sta bsel
  jsr draw_cursor
  jsr blit_window
  rts
: lda padnew
  and #BTN_B
  beq :+
  lda #ST_FIELD
  sta gstate
  jsr clear_window_restore
  jsr blit_window
  rts
: lda padnew
  and #BTN_A
  beq @ret
  lda #ST_FIELD
  sta gstate
  jsr clear_window_restore
  jsr blit_window
  lda bsel
  cmp #0
  bne :+
  jsr do_action
  rts
: cmp #1
  bne :+
  ; 法術
  lda flags
  and #F_QUAN
  bne :+
  rts
: cmp #2
  bne :+
  ; 調查
  jsr do_search
  rts
: ; 狀態
  rts
@ret:
  rts

do_search:
  lda #<str_found
  sta sptr
  lda #>str_found
  sta sptr+1
  lda #0
  sta dset
  lda #0
  sta dflag
  jsr open_dialog
  rts

; ------------------------------------------------------------ BATTLE
enter_battle:
  jsr battle_setup
  lda #ST_BATTLE
  sta gstate
  lda #BS_CHOOSE
  sta bsub
  lda #0
  sta bsel
  jsr build_battle_nt
  jsr blit_full
  jsr draw_battle_cursor
  lda #$FF
  sta lbsp
  rts

battle_setup:
  ; index for stats: 0,1,2 normal, 3 boss
  ldx btype
  stx tmp+7
  lda et_hp,x
  sta behp
  sta behpmax
  lda et_atk,x
  sta beatk
  lda et_def,x
  sta bedef
  lda et_exp,x
  sta bexp
  lda et_gold,x
  sta bgold
  rts

build_battle_nt:
  ; black backdrop (Dragon-Quest style) - distinct from the blue sea/palace
  ldx #0
  lda #BLANK
@fill:
  sta nt,x
  inx
  bne @fill
  ldx #0
@fill2:
  sta nt+256,x
  inx
  bne @fill2
  ldx #0
@fill3:
  sta nt+512,x
  inx
  bne @fill3
  ldx #0
  lda #0
@atf:
  sta at,x
  inx
  cpx #64
  bne @atf
  jsr draw_status_static
  jsr update_status
  lda #0
  sta tmp+10             ; clear any pending battle message pointer
  sta tmp+11
  jsr draw_battle_window
  rts

draw_battle_window:
  ; clear rows 17..22
  lda #17
  sta wro
@row:
  lda #1
  sta wco
@col:
  lda #BLANK
  jsr plot
  inc wco
  lda wco
  cmp #31
  bcc @col
  inc wro
  lda wro
  cmp #23
  bcc @row
  ; commands (2x2 grid; hanzi are 2 tile-rows tall)
  ldx #0
@cm:
  cpx #4
  bcs @msg
  stx tmp+7
  lda bat_row,x
  sta wro
  lda bat_col,x
  sta wco
  lda bat_lo,x
  sta sptr
  lda bat_hi,x
  sta sptr+1
  jsr draw_text
  ldx tmp+7
  inx
  jmp @cm
@msg:
  jsr draw_msg_line
  rts

bat_row: .byte 19,19,21,21
bat_col: .byte 3,11,3,11
bat_lo: .byte <str_bat_atk,<str_bat_mag,<str_bat_itm,<str_bat_run
bat_hi: .byte >str_bat_atk,>str_bat_mag,>str_bat_itm,>str_bat_run

draw_msg_line:
  ; clear row 17
  lda #17
  sta wro
  lda #1
  sta wco
: lda #BLANK
  jsr plot
  inc wco
  lda wco
  cmp #31
  bcc :-
  ; msg in tmp+10/+11 (string ptr) if set
  lda tmp+11
  beq @none
  lda #17
  sta wro
  lda #2
  sta wco
  lda tmp+10
  sta sptr
  lda tmp+11
  sta sptr+1
  jsr draw_text
@none:
  rts

set_msg:
  ; A=lo, X=hi
  sta tmp+10
  stx tmp+11
  rts

draw_battle_cursor:
  ldx #0
@c:
  stx tmp+7
  lda bat_row,x
  sta wro
  lda bat_col,x
  sec
  sbc #2
  sta wco
  lda #BLANK
  jsr plot
  ldx tmp+7
  inx
  cpx #4
  bcc @c
  ldx bsel
  lda bat_row,x
  sta wro
  lda bat_col,x
  sec
  sbc #2
  sta wco
  lda #$2E            ; '>' tile
  jsr plot
  lda #1
  sta wco
  lda #18
  sta wro
  lda #30
  sta tmp+2
  lda #5
  sta tmp+3
  jmp blit_rect

st_battle:
  lda bsub
  cmp #BS_CHOOSE
  bne :+
  jmp bt_choose
: cmp #BS_HMSG
  bne :+
  jmp bt_hmsg
: cmp #BS_EMSG
  bne :+
  jmp bt_emsg
: cmp #BS_WIN
  bne :+
  jmp bt_win
: cmp #BS_LOSE
  bne :+
  jmp bt_lose
: cmp #BS_DONE
  bne :+
  jmp bt_done
: rts

bt_done:
  dec btimer
  bne @ret
  lda #ST_FIELD
  sta gstate
  jsr load_area_soft
@ret:
  rts

bt_choose:
  ; input (only redraw cursor when the selection changes)
  lda padnew
  and #BTN_DOWN
  beq :+
  lda bsel
  clc
  adc #1
  and #3
  sta bsel
  jsr draw_battle_cursor
  rts
: lda padnew
  and #BTN_UP
  beq :+
  lda bsel
  sec
  sbc #1
  and #3
  sta bsel
  jsr draw_battle_cursor
  rts
: lda padnew
  and #BTN_A
  beq @ret
  jsr hero_act
@ret:
  rts

hero_act:
  lda bsel
  cmp #0
  bne :+
  jmp act_attack
: cmp #1
  bne :+
  jmp act_magic
: cmp #2
  bne :+
  jmp act_item
: jmp act_run

act_attack:
  jsr rand
  and #3
  clc
  adc patkn
  sec
  sbc bedef
  bcs :+
  lda #1
: sta tmp+6
  jsr enemy_damage
  lda #<str_bs_hit
  sta tmp+10
  lda #>str_bs_hit
  sta tmp+11
  lda #BS_HMSG
  sta bsub
  lda #30
  sta btimer
  jsr draw_msg_line
  lda #1
  sta wco
  lda #17
  sta wro
  lda #30
  sta tmp+2
  lda #1
  sta tmp+3
  jsr blit_rect
  rts

act_magic:
  lda pmp
  cmp #4
  bcs :+
  ; not enough - treat as attack msg
  lda #<str_bs_hit
  sta tmp+10
  lda #>str_bs_hit
  sta tmp+11
  lda #BS_HMSG
  sta bsub
  lda #20
  sta btimer
  jsr draw_msg_line
  jsr blit_msg
  rts
: lda pmp
  sec
  sbc #4
  sta pmp
  jsr update_status
  jsr rand
  and #3
  clc
  adc #10
  sta tmp+6
  lda plv
  sta tmp+7
  asl tmp+7
  clc
  lda tmp+7
  adc plv              ; 3*plv
  clc
  adc tmp+6
  sta tmp+6
  jsr enemy_damage
  lda #<str_bs_mag
  sta tmp+10
  lda #>str_bs_mag
  sta tmp+11
  lda #BS_HMSG
  sta bsub
  lda #30
  sta btimer
  jsr draw_msg_line
  jsr blit_msg
  rts

act_item:
  lda pitems
  bne :+
  ; none
  lda #<str_bs_hit
  sta tmp+10
  lda #>str_bs_hit
  sta tmp+11
  lda #BS_HMSG
  sta bsub
  lda #16
  sta btimer
  jsr draw_msg_line
  jsr blit_msg
  rts
: dec pitems
  lda hpval
  clc
  adc #20
  cmp hpmax
  bcc :+
  lda hpmax
: sta hpval
  jsr update_status
  lda #<str_bs_itm
  sta tmp+10
  lda #>str_bs_itm
  sta tmp+11
  lda #BS_HMSG
  sta bsub
  lda #24
  sta btimer
  jsr draw_msg_line
  jsr blit_msg
  rts

act_run:
  lda btype
  cmp #9
  beq @fail
  jsr rand
  and #1
  beq @fail
  ; escaped
  lda #<str_bs_run
  sta tmp+10
  lda #>str_bs_run
  sta tmp+11
  lda #BS_DONE
  sta bsub
  lda #24
  sta btimer
  jsr draw_msg_line
  jsr blit_msg
  rts
@fail:
  lda #<str_bs_hit
  sta tmp+10
  lda #>str_bs_hit
  sta tmp+11
  lda #BS_EMSG
  sta bsub
  lda #20
  sta btimer
  ; enemy still attacks next
  jsr draw_msg_line
  jsr blit_msg
  rts

blit_msg:
  lda #1
  sta wco
  lda #17
  sta wro
  lda #30
  sta tmp+2
  lda #1
  sta tmp+3
  jmp blit_rect

enemy_damage:
  lda behp
  sec
  sbc tmp+6
  bcs :+
  lda #0
: sta behp
  rts

bt_hmsg:
  dec btimer
  bne @ret
  lda behp
  bne @enemy
  jmp bt_win_enter
@enemy:
  jsr enemy_attack
  lda #BS_EMSG
  sta bsub
  lda #30
  sta btimer
  jsr draw_msg_line
  jsr blit_msg
@ret:
  rts

bt_emsg:
  dec btimer
  bne @ret
  lda hpval
  bne @back
  jmp bt_lose_enter
@back:
  lda #BS_CHOOSE
  sta bsub
  jsr draw_battle_window
  lda #1
  sta wco
  lda #17
  sta wro
  lda #30
  sta tmp+2
  lda #6
  sta tmp+3
  jsr blit_rect
  jsr draw_battle_cursor
  jsr update_status
@ret:
  rts

bt_win_enter:
  ; award
  lda pexp
  clc
  adc bexp
  sta pexp
  lda pgold
  clc
  adc bgold
  sta pgold
  jsr level_check
  ; remove field enemy
  ldx beidx
  cpx #8
  bcs @nofield
  lda #0
  sta en_e,x
@nofield:
  ; message
  lda #<str_bs_win
  sta tmp+10
  lda #>str_bs_win
  sta tmp+11
  lda #BS_WIN
  sta bsub
  lda #40
  sta btimer
  jsr draw_msg_line
  jsr blit_msg
  rts

bt_win:
  dec btimer
  bne @ret
  lda btype
  cmp #7
  bne :+
  lda flags
  ora #F_BOSS4
  sta flags
: lda btype
  cmp #8
  bne :+
  lda flags
  ora #F_BOSS6
  sta flags
: lda btype
  cmp #9
  beq @cleared
  ; return to field
  lda #ST_FIELD
  sta gstate
  lda #1
  sta wco
  lda #17
  sta wro
  lda #30
  sta tmp+2
  lda #7
  sta tmp+3
  jsr blit_rect
  jsr load_area_soft
  rts
@cleared:
  jsr enter_clear
@ret:
  rts

bt_lose_enter:
  lda #<str_bs_dead
  sta tmp+10
  lda #>str_bs_dead
  sta tmp+11
  lda #BS_LOSE
  sta bsub
  lda #60
  sta btimer
  jsr draw_msg_line
  jsr blit_msg
  rts

bt_lose:
  dec btimer
  bne :+
  jsr enter_over
: rts

; re-draw current area (field) screens after a battle, keeping object state
load_area_soft:
  jsr build_map_nt
  jsr build_attr
  jsr draw_status_static
  jsr update_status
  jsr blit_full
  rts

level_check:
  lda plv
  cmp #6
  bcs @done
  lda pexp
  cmp pnexp
  bcc @done
  inc plv
  ldx plv
  dex
  lda hero_hpmax,x
  sta hpmax
  sta hpval
  lda hero_mpmax,x
  sta pmpmax
  sta pmp
  lda lvl_exp,x
  sta pnexp
  jsr recalc_stats
  jsr update_status
@done:
  rts

enemy_attack:
  jsr rand
  and #3
  clc
  adc beatk
  sec
  sbc pdefn
  bcs :+
  lda #1
: sta tmp+6
  lda hpval
  sec
  sbc tmp+6
  bcs :+
  lda #0
: sta hpval
  rts

; ------------------------------------------------------------ CLEAR / OVER
enter_clear:
  lda #ST_CLEAR
  sta gstate
  lda #0
  sta cpu
  jsr build_clear_nt
  jsr blit_full
  rts

build_clear_nt:
  ; fill
  ldx #0
  lda #BLANK
: sta nt,x
  inx
  bne :-
  ldx #0
: sta nt+256,x
  inx
  bne :-
  ldx #0
: sta nt+512,x
  inx
  bne :-
  ldx #0
: sta nt+768,x
  inx
  cpx #192
  bne :-
  lda #0
  ldx #0
: sta at,x
  inx
  cpx #64
  bne :-
  ; decorative star row above the banner
  lda #5
  sta wro
  lda #12
  sta wco
: lda #T_STAR
  jsr plot
  inc wco
  inc wco
  lda wco
  cmp #21
  bcc :-
  ; 過關 / 哪吒除妖 as ONE streamed string (a single window load)
  lda #9
  sta wro
  lda #12
  sta wco
  lda #<str_clear_banner
  sta sptr
  lda #>str_clear_banner
  sta sptr+1
  jsr draw_text
  rts

st_clear:
  lda padnew
  and #BTN_START
  beq @ret
  jsr build_title
  jsr blit_full
  lda #ST_TITLE
  sta gstate
@ret:
  rts

enter_over:
  lda #ST_OVER
  sta gstate
  jsr build_over_nt
  jsr blit_full
  rts

build_over_nt:
  ldx #0
  lda #BLANK
: sta nt,x
  inx
  bne :-
  ldx #0
: sta nt+256,x
  inx
  bne :-
  ldx #0
: sta nt+512,x
  inx
  bne :-
  ldx #0
: sta nt+768,x
  inx
  cpx #192
  bne :-
  lda #0
  ldx #0
: sta at,x
  inx
  cpx #64
  bne :-
  lda #9
  sta wro
  lda #15
  sta wco
  lda #<str_bs_dead
  sta sptr
  lda #>str_bs_dead
  sta sptr+1
  jsr draw_text
  rts

st_over:
  lda padnew
  and #BTN_START
  beq @ret
  jsr build_title
  jsr blit_full
  lda #ST_TITLE
  sta gstate
@ret:
  rts

; ------------------------------------------------------------ OAM build
build_oam:
  jsr clear_oam
  lda #0
  sta osc
  lda gstate
  cmp #ST_BATTLE
  beq @battle
  cmp #ST_TITLE
  beq @done
  cmp #ST_CLEAR
  beq @done
  cmp #ST_OVER
  beq @done
  jsr put_player_oam
  jsr put_npc_oam
  jsr put_enemy_oam
@done:
  rts
@battle:
  jsr put_battle_enemy_oam
  rts

put_spr:
  ; tmp+0=x tmp+1=y tmp+2=tile tmp+3=attr
  ldx osc
  lda tmp+1
  sta $0200,x
  lda tmp+2
  sta $0201,x
  lda tmp+3
  sta $0202,x
  lda tmp+0
  sta $0203,x
  txa
  clc
  adc #4
  sta osc
  rts

put16:
  ; ptr -> 4 tiles, tmp+0=x, tmp+1=y, tmp+3=attr, tmp+4=flip(0/1)
  ldy #0
  lda (ptr),y
  sta tmp+2
  lda tmp+4
  beq :+
  lda (ptr),y
  sta tmp+2
  ; flip: use tile1 first
  ldy #1
  lda (ptr),y
  sta tmp+2
: jsr put_spr
  ; TR
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  ldy #1
  lda tmp+4
  beq :+
  ldy #0
: lda (ptr),y
  sta tmp+2
  jsr put_spr
  ; restore x, y+8
  lda tmp+0
  sec
  sbc #8
  sta tmp+0
  lda tmp+1
  clc
  adc #8
  sta tmp+1
  ldy #2
  lda tmp+4
  beq :+
  ldy #3
: lda (ptr),y
  sta tmp+2
  jsr put_spr
  ; BR
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  inc tmp+0
  ldy #3
  lda tmp+4
  beq :+
  ldy #2
: lda (ptr),y
  sta tmp+2
  jsr put_spr
  ; restore
  lda tmp+0
  sec
  sbc #8
  sta tmp+0
  lda tmp+1
  sec
  sbc #8
  sta tmp+1
  rts

put_player_oam:
  lda pdir
  cmp #2
  bcc @du
  lda #4
  jmp @f
@du:
  asl a
@f:
  clc
  adc pfr
  asl a
  asl a
  sta tmp+6
  clc
  lda #<nezha_tiles
  adc tmp+6
  sta ptr
  lda #>nezha_tiles
  adc #0
  sta ptr+1
  lda px
  sta tmp+0
  lda py
  sta tmp+1
  lda #0
  sta tmp+3
  sta tmp+4
  lda pdir
  cmp #3
  bne :+
  lda #$40
  sta tmp+3
  lda #1
  sta tmp+4
: jsr put16
  rts

put_npc_oam:
  ldx #0
@l:
  cpx np_num
  bcs @done
  stx tmp+7
  lda np_k,x
  asl a
  asl a
  clc
  lda #<npc_tiles
  adc tmp+7            ; (use reg trick below)
  ; compute ptr = npc_tiles + kind*4
  lda np_k,x
  asl a
  asl a
  sta tmp+6
  clc
  lda #<npc_tiles
  adc tmp+6
  sta ptr
  lda #>npc_tiles
  adc #0
  sta ptr+1
  lda np_x,x
  sta tmp+0
  lda np_y,x
  sta tmp+1
  lda #2
  sta tmp+3
  lda #0
  sta tmp+4
  jsr put16
  ldx tmp+7
  inx
  jmp @l
@done:
  rts

put_enemy_oam:
  ldx #0
@l:
  cpx en_num
  bcs @done
  lda en_e,x
  beq @next
  stx tmp+7
  lda en_t,x
  tax
  lda et_spr,x
  cmp #3
  beq @boss
  jsr enemy_tiles_ptr
  lda frame
  and #8
  beq :+
  clc
  lda ptr
  adc #4
  sta ptr
  lda ptr+1
  adc #0
  sta ptr+1
: ldx tmp+7
  lda en_x,x
  sta tmp+0
  lda en_y,x
  sta tmp+1
  lda #1
  sta tmp+3
  lda #0
  sta tmp+4
  jsr put16
  jmp @next2
@boss:
  ldx tmp+7
  lda en_x,x
  sta tmp+8
  lda en_y,x
  sta tmp+9
  jsr put_boss_oam
@next2:
  ldx tmp+7
@next:
  inx
  jmp @l
@done:
  rts

enemy_tiles_ptr:
  tax
  lda etiles_lo,x
  sta ptr
  lda etiles_hi,x
  sta ptr+1
  rts
etiles_lo: .byte <en_shrimp,<en_crab,<en_yaksha
etiles_hi: .byte >en_shrimp,>en_crab,>en_yaksha

put_boss_oam:
  ; base x/y in tmp+8/tmp+9; draws 3x3 from boss_tiles
  lda #<boss_tiles
  sta ptr
  lda #>boss_tiles
  sta ptr+1
  lda frame
  and #8
  beq :+
  clc
  lda ptr
  adc #9
  sta ptr
  lda ptr+1
  adc #0
  sta ptr+1
: lda #0
  sta tmp+5
@r:
  lda tmp+5
  cmp #3
  bcs @done
  lda #0
  sta tmp+6
@c:
  lda tmp+6
  cmp #3
  bcs @nr
  lda tmp+5
  asl a
  clc
  adc tmp+5
  clc
  adc tmp+6
  tay
  lda (ptr),y
  sta tmp+2
  lda tmp+6
  asl a
  asl a
  asl a
  clc
  adc tmp+8
  sta tmp+0
  lda tmp+5
  asl a
  asl a
  asl a
  clc
  adc tmp+9
  sta tmp+1
  lda #3
  sta tmp+3
  jsr put_spr
  inc tmp+6
  jmp @c
@nr:
  inc tmp+5
  jmp @r
@done:
  rts

put_battle_enemy_oam:
  ldx btype
  lda et_spr,x
  cmp #3
  beq @boss
  jsr enemy_tiles_ptr
  lda #120
  sta tmp+0
  lda #40
  sta tmp+1
  lda #1
  sta tmp+3
  lda #0
  sta tmp+4
  jsr put16
  rts
@boss:
  lda #116
  sta tmp+8
  lda #32
  sta tmp+9
  jsr put_boss_oam
  rts

; ------------------------------------------------------------ CPU
cpu_think:
  ; produce pad + padnew; simple timer based
  lda #0
  sta pad
  sta padnew
  inc cptmr
  lda gstate
  cmp #ST_TITLE
  bne :+
  ; press START every 20 frames
  lda cptmr
  and #31
  bne @ret
  lda #BTN_START
  sta pad
  sta padnew
  rts
: cmp #ST_FIELD
  bne :+
  jmp cpu_field
: cmp #ST_DIALOG
  bne :+
  jmp cpu_press_a
: cmp #ST_MENU
  bne :+
  jmp cpu_press_a
: cmp #ST_BATTLE
  bne :+
  jmp cpu_battle
: cmp #ST_CLEAR
  bne @ret
  rts
@ret:
  rts

cpu_press_a:
  lda cptmr
  and #15
  bne @ret
  lda #BTN_A
  sta pad
  sta padnew
@ret:
  rts

cpu_field:
  ; talk if a npc is near and flagged; otherwise navigate waypoints
  lda area
  jsr cpu_base
  ; ptr2 = cpu_data + base
  clc
  lda #<cpu_data
  adc ptr2
  sta ptr
  lda #>cpu_data
  adc ptr2+1
  sta ptr+1
  ldy #0
  lda (ptr),y          ; count
  sta tmp+5
  lda cpidx
  cmp tmp+5
  bmi @c1
  jmp @done            ; all waypoints done
@c1:
  ; entry offset = 1 + cpidx*3
  lda cpidx
  sta tmp+6
  asl a
  clc
  adc tmp+6            ; cpidx*3
  clc
  adc #1
  tay
  lda (ptr),y          ; kind
  sta tmp+7
  iny
  lda (ptr),y          ; x
  sta tmp+8
  iny
  lda (ptr),y          ; y
  sta tmp+9
  ; arrived at waypoint?
  lda px
  sec
  sbc tmp+8
  bcs :+
  eor #$FF
  clc
  adc #1
: cmp #7
  bcs @move
  lda py
  sec
  sbc tmp+9
  bcs :+
  eor #$FF
  clc
  adc #1
: cmp #7
  bcs @move
  ; arrived
  lda tmp+7
  cmp #1
  bne @arrive
  jsr cpu_talk
@arrive:
  lda cpidx
  clc
  adc #1
  cmp tmp+5
  bcs @keep            ; last waypoint: keep pushing into the gate
  inc cpidx
  rts
@keep:
  jmp @move
@move:
  ; choose axis
  lda px
  cmp tmp+8
  bcc @right
  bne @left
  ; px aligned; move y
  lda py
  cmp tmp+9
  bcc @down
  bne @up
  rts
@right:
  lda #BTN_RIGHT
  jmp @setpad
@left:
  lda #BTN_LEFT
  jmp @setpad
@down:
  lda #BTN_DOWN
  jmp @setpad
@up:
  lda #BTN_UP
@setpad:
  sta pad
  rts
@done:
  rts

cpu_base:
  ; A=area -> ptr2=base offset
  tax
  lda cpu_base_lo,x
  sta ptr2
  lda cpu_base_hi,x
  sta ptr2+1
  rts


cpu_talk:
  ; find nearest npc and open its dialog
  jsr near_npc
  cmp #$FF
  beq @nearest_fallback
  tax
  lda np_k,x
  cmp #0
  bne @sage
  lda #<str_npc_lijing
  sta sptr
  lda #>str_npc_lijing
  sta sptr+1
  lda #F_LIJING
  sta dset
  jmp @go
@sage:
  lda #<str_npc_sage
  sta sptr
  lda #>str_npc_sage
  sta sptr+1
  lda #F_QUAN
  sta dset
@go:
  lda #0
  sta dflag
  jsr open_dialog
  rts
@nearest_fallback:
  rts

cpu_battle:
  lda bsub
  cmp #BS_CHOOSE
  beq @choose
  ; advance messages automatically handled by timer; do nothing
  rts
@choose:
  jsr cpu_battle_decide
  lda bsel
  cmp lbsp
  beq @nordraw      ; only redraw the cursor when the choice changes
  sta lbsp
  jsr draw_battle_cursor
@nordraw:
  ; confirm after a short delay
  lda cptmr
  and #7
  bne @ret
  lda #BTN_A
  sta pad
  sta padnew
@ret:
  rts

cpu_battle_decide:
  ; if HP low and items -> 仙丹 (bsel=2)
  lda hpval
  cmp #12
  bcs :+
  lda pitems
  beq :+
  lda #2
  sta bsel
  rts
: lda pmp
  cmp #4
  bcc :+
  ; use magic
  lda #1
  sta bsel
  rts
: lda #0
  sta bsel
  rts

; ------------------------------------------------------------ RNG
rand:
  lda rngs
  lsr a
  bcc :+
  eor #$B8
: sta rngs
  rts

; ------------------------------------------------------------ vectors
.segment "VECTORS"
  .word nmi
  .word reset
  .word irq

.segment "RODATA"
.include "data.inc"
