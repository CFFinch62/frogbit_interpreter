
[general]
version=1.01
screen=1280,1024
autostepdelay=1
args=

[mainform]
windowpos=12,436,726,565,0
splitpos=50,1,0

[watches]
expression=line

[fileviews]
view=data,16,138,337,300,0
view=report,362,134,435,300,0

[notes]
windowpos=740,458,495,465,0
note=
note=This example shows how to do what 'skiplines1' does but using read instead of the skip lines command.
note=
note=The purpose of the program is to skip over a "header section" and then copy the rest of the input file.  For the purposes of the example a header section is terminated by a line beginning with "==".
