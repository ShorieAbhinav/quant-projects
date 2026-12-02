# CS/SE 4348.005 Operating Systems Concepts: Project 1

## Team Members
- Abhinav Shorie
- [Partner Name]

## Description
A concurrent prefix sum program for Linux. The main process reads the input array, creates m worker processes with fork(), and the workers run the Hillis and Steele algorithm in shared memory created with shmget(). Each iteration, the indices 0 to n-1 are divided as evenly as possible among the workers, and each index is computed by exactly one worker. A separate row of flags in shared memory acts as the barrier for each iteration, so no worker starts the next iteration until all workers finish the current one. No locks, semaphores, or atomic instructions are used. The main process waits for all workers, writes the output file, detaches from shared memory, and removes the shared memory segment.

## Build
Run on a department machine (cs1, cs2, or giant):

    make

This produces the executable my-sum. To remove it:

    make clean

## Run
    ./my-sum n m input_file output_file

- n: number of elements to read from the input file (n must be at least 1)
- m: number of worker processes (1 <= m <= n)
- input_file: at least n whitespace separated signed integers
- output_file: receives exactly n whitespace separated prefix sums

Example:

    echo "1 2 3 4 5 6 7 8" > input.txt
    ./my-sum 8 5 input.txt output.txt
    cat output.txt

Expected output:

    1 3 6 10 15 21 28 36

## Error Handling
On an error the program prints a message to standard error, exits with status 1, stops any workers, detaches from shared memory, and removes the shared memory segment. Handled cases include:
- wrong number of arguments
- invalid n or m (non integer, n <= 0, m <= 0, or m > n)
- failure to open, read, or write a file
- fewer than n valid integers in the input file
- failure of fork, shmget, shmat, shmdt, shmctl, or waitpid
- abnormal termination of a worker process

## Files
- my-sum.cpp: source code
- Makefile: builds my-sum with g++ (C++17)
- README.md: this file
