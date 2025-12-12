
[general]
version=1.01
screen=1280,1024
autostepdelay=1
args=Screen

[mainform]
windowpos=5,382,876,578,0
splitpos=50,1,0

[watches]
expression=filePath
expression=line
expression=section
expression=searchString
expression=arg 1

[fileviews]
view=output,455,80,435,300,0
view=input,15,80,435,300,0

[notes]
windowpos=899,386,380,574,0
note=
note=This example searches for a search-string in all .INI files in a given directory.
note=
note=Rather than just reporting the line that was found this search program is designed for .INI files and any lines found are reported along with the name of the .INI file and the section the line was found in.
note=
note=The search-string is passed as a command-line argument, to change it select 'Run/Command Line' from the menu.
