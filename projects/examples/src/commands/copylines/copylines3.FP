
[general]
version=1.01
screen=1280,1024
autostepdelay=1
args=

[mainform]
windowpos=25,439,725,559,0
splitpos=50,1,0

[watches]
expression=line

[fileviews]
view=output,460,80,435,348,0
view=input,17,80,435,348,0

[notes]
windowpos=771,438,435,464,0
note=
note=This example illustrates how the copy lines and skip lines commands can be used in a loop to selectively copy whole chunks of a file.
note=
note=The task of the program is to remove 'detail-sections' from an input file ... where a detail-section is everything between:
note= - a line beginning with "Detailed Analysis" and
note= - a line beginning with "Group"
note=
note=The "Group" line marks the start of the next group summary and _is_ written to the output.
