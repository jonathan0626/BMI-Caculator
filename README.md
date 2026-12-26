# Adult BMI calculator

A single-file C++17 calculator for adults aged 20 and older. Enter weight in kilograms and height in centimetres, or launch without arguments for guided prompts in Traditional Chinese.

```console
$ ./build/bmi 65 170
BMI 22.49 kg/m² · Healthy weight
```

## Build and run

**Linux or macOS** · Use a modern C++17 compiler and standard library with floating-point `std::to_chars` support.

```sh
mkdir -p build
c++ -std=c++17 -Wall -Wextra -Wpedantic bmi.cpp -o build/bmi
./build/bmi
```

**Windows** · Use a Visual Studio Developer Command Prompt with UTF-8 enabled.

```bat
chcp 65001
if not exist build mkdir build
cl /std:c++17 /EHsc /W4 /utf-8 /Fo:build\bmi.obj /Fe:build\bmi.exe bmi.cpp
build\bmi.exe
```

Choose `1` to start or `0` to exit. Supply the numbers alone, without unit suffixes. The calculator rejects incomplete, nonfinite and nonpositive inputs. A height below 10 cm triggers a reminder to check the units.

In the guided prompts, you can correct an invalid measurement without retyping the previous one. In command-line mode, invalid arguments return exit code 1 immediately, so scripts never have to answer a prompt.

## Reading the result

BMI is weight in kilograms divided by the square of height in metres. The calculator uses the [CDC adult BMI categories](https://www.cdc.gov/bmi/adult-calculator/bmi-categories.html) and classifies the unrounded result. It keeps extra digits when rounding would display a different category.

| BMI (kg/m²) | Category |
| --- | --- |
| Below 18.5 | Underweight |
| 18.5 to under 25 | Healthy weight |
| 25 to under 30 | Overweight |
| 30 and above | Obesity |

For educational use. BMI is a screening measure and cannot diagnose a health condition.

## Tests

After building, run `python3 -m unittest discover -s tests -v` from the repository root. On Windows, use `python` in place of `python3`. The suite exercises the compiled program and requires only the Python standard library.
