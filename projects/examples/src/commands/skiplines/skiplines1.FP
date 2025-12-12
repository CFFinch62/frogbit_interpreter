
[general]
version=1.01
screen=1280,1024
autostepdelay=1
args=

[mainform]
windowpos=10,390,677,624,0
splitpos=60,1,0

[watches]
expression=line

[fileviews]
view=data,0,80,435,300,0
view=report,442,80,435,300,0

[notes]
windowpos=700,421,435,457,0
note=
note=This example illustrates the use of the 'skip lines' command.
note=
note=The purpose of the program is to skip over a "header section" and then copy the rest of the input file.  For the purposes of the example a header section is terminated by a line beginning with "==".
note=
note=See also the skiplines2 project which does the same thing using the read command instead of the skip lines command.
