# Mini C Compiler

A mini compiler for a subset of the C programming language built in Python.

## Features

- Lexical analysis (tokenizer)
- Recursive descent parser
- AST generation
- Intermediate Representation (IR) generation
- Interpreter for executing programs
- Flask interface to visualize AST and IR

## Tech Stack

Python, Flask

## Project Structure

lexer.py – token generation  
parser.py – syntax analysis  
ir_generator.py – IR generation  
interpreter.py – program execution  
app.py – web interface

## Run the project

```bash
pip install flask
python app.py

Open browser:

http://localhost:5000
