
[general]
version=1.01
screen=1280,1024
autostepdelay=1
args=
shortcutargs=
shortcutdir=C:\WIN95\Start Menu\Programs\StartUp

[mainform]
windowpos=137,267,677,621,0
splitpos=64,1,0

[watches]
expression=chosenItem
expression=line

[notes]
windowpos=816,270,435,685,0
note=
note=When you run this application and then press F11 it pops up a menu of actions for you to select from.  The actions are taken from the input file given as the first command-line argument, defaulting to "faves.txt".
note=
note=Apart from comment lines and blank lines each line in the input file is a single lower-case letter followed by a space and a line of text.  The interpretation of a line depends on what letter it starts with :-
note=
note= t: sets text in a window
note= k: types keystrokes
note= x: executes a program or document
note= r: reloads the input file and restarts
note= q: quits the program
note=
note=You need to edit the sample file with your own name, email address etc. before you can use it properly.
note=
note=You can use this file :-
note=
note=* In Windows file dialog boxes for selecting a file to open or save to.  You'd put full file paths into the input file, starting each line with "t ".
note=
note=* In WWW browser forms which demand your name, email address etc.
note=
note=* To extend programs like Notepad - try the '{alt S}E' entry in the example faves.txt.
note=
note=You can use this utility in most text editors (but not generally in word-processors), web-browser forms and any other Windows dialog box - just put the strings you want to be able to select into the file 'faves.txt' before running this utility.
