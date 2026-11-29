#!/usr/bin/env bash

echo "Extracting Compressed files.." >&2

# checking correct amount of arguments:
if [ $# -lt 2 ]; then
    echo "Usage: $0 <source_dir_path> <target_dir_path>"
    exit 1
fi


# checking source dir exists:
SOURCE_DIR="$1"
if [ ! -d "$SOURCE_DIR" ]; then
    echo "Invalid source directory: $SOURCE_DIR" >&2
    exit 1
fi
SOURCE_DIR="$(realpath "$1")"


# creating target dir if does'nt exist:
OUTPUT_PATH="$2"
mkdir -p "$OUTPUT_PATH" || {
    echo "Failed to create output directory: $OUTPUT_PATH" >&2
    exit 1
}
OUTPUT_PATH="$(realpath "$OUTPUT_PATH")"



# checking if the necessary tools exist for unzipping:
if command -v unzip >/dev/null 2>&1; then
    :
else
    echo "$0: Unable to locate uzip command to extract file ... please install uzip and try again"
    exit 1
fi


# iterating over all zip files in dataset directory:
file_counter=0
for filename in "$SOURCE_DIR"/*; do
    if [ -f "$filename" ]; then

        extesnsion="${filename##*.}"
        if [ "$extesnsion" = "zip" ]; then # creating output path for each .zip and unzipping there:

            out_dir_name="$(basename "$filename")" 
            out_dir_name="${out_dir_name%.zip}" 
            out_full_path="$OUTPUT_PATH/$out_dir_name"
            #echo "full path out: $out_full_path"
            mkdir -p "$out_full_path"
            unzip "$filename" -d "$out_full_path"
            

            ((file_counter++))
            
        else
            echo "found an unepected file type: $filename"
        fi
    fi
done
echo "Successfully found and extracted a total of $file_counter zip files, under"
