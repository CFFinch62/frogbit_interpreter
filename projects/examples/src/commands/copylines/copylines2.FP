
[general]
version=1.01
screen=1280,1024
autostepdelay=1
args=

[mainform]
windowpos=22,472,672,472,0
splitpos=57,1,0

[watches]
expression=line

[fileviews]
view=report,472,80,436,345,0
view=data,18,80,443,344,0

[notes]
windowpos=716,464,506,492,0
note=
note=This example shows how to do what 'copylines1' does but using read and write instead of the copy lines command.
note=
note=The purpose of the program is to remove "separator" lines and to stop when a "terminator line" is read.  For the purposes of the example a separator line is one that begins with "--" and a terminator line is one that contains "***END***".
