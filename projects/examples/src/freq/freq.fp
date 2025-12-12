
[general]
version=1.01
screen=1280,1024
autostepdelay=1
args=

[mainform]
windowpos=0,384,740,586,0
splitpos=55,1,0

[watches]
expression=line
expression=country
expression=sex
expression=stage
expression=age

[fileviews]
view=output,607,101,663,278,0
view=input,0,101,600,280,0
view=years,752,386,256,212,0
view=counts,1020,385,220,214,0

[notes]
windowpos=751,628,522,340,0
note=
note=This project is an example of extracting data from a report and outputting it in a more compact format.
note=
note=Most of the input data lines consist of a series of numbers delimited by "|"s with spaces around them.  To see the input-file press F8 a few times to step past the input command at the start of the program and then look at the file-view for the input file.
note=
note=The output is in comma-separated format, suitable for reading into Microsoft Excel (for example) for further analysis.
note=
note=This program uses a number of advanced features :-
note= - the matches operator in a 'do while matches' loop
note= - auxiliary file-variables (years and counts)
note= - the merge (|) operator
