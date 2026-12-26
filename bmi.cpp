#include <charconv>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <sstream>
#include <string>
#include <string_view>

namespace {

bool measurement(const std::string& line, double& value) {
    std::istringstream input(line);
    if (!(input >> value) || !std::isfinite(value) || value <= 0) {
        return false;
    }
    input >> std::ws;
    return input.eof();
}

bool readMeasurement(const char* argument, double& value, double minimum,
                     std::string_view prompt, std::string_view error) {
    std::string line;
    for (;;) {
        if (argument) {
            line = argument;
        } else {
            std::cout << prompt << '\n';
            if (!std::getline(std::cin, line)) {
                std::cerr << "輸入未完成。\n";
                return false;
            }
        }
        if (measurement(line, value) && value >= minimum) return true;
        std::cerr << error << '\n';
        if (argument) return false;
    }
}

std::string_view category(double bmi) {
    if (bmi < 18.5) return "Underweight";
    if (bmi < 25.0) return "Healthy weight";
    if (bmi < 30.0) return "Overweight";
    return "Obesity";
}

double calculate(double kg, double cm) {
    const double value = kg * 10000.0 / (cm * cm);
    // Decimal inputs and the arithmetic can shift an exact cutoff by a few
    // representable values. Only absorb errors at floating-point precision.
    for (double cutoff : {18.5, 25.0, 30.0}) {
        const double tolerance = 4 * std::numeric_limits<double>::epsilon() * cutoff;
        if (std::abs(value - cutoff) <= tolerance) return cutoff;
    }
    return value;
}

std::string display(double bmi) {
    // Preserve extra digits if rounding would contradict the category.
    if (bmi < 0.005 || bmi > 10000 || category(std::round(bmi * 100) / 100) != category(bmi)) {
        char digits[64];
        const auto result = std::to_chars(digits, digits + sizeof digits, bmi);
        return {digits, result.ptr};
    }
    std::ostringstream text;
    text << std::fixed << std::setprecision(2) << bmi;
    return text.str();
}

void usage(std::ostream& out) {
    out << "bmi [WEIGHT_KG HEIGHT_CM]\n"
           "Adult BMI (age 20+). Run without arguments for Chinese prompts.\n";
}

}  // namespace

int main(int argc, char* argv[]) {
    if (argc == 1) {
        std::cout << "成人 BMI 計算器（20 歲以上）\n"
                     "輸入 1 開始，輸入 0 離開\n";
        std::string line;
        if (!std::getline(std::cin, line)) return 0;
        std::istringstream menu(line);
        std::string choice, extra;
        if (!(menu >> choice) || (menu >> extra) || (choice != "0" && choice != "1")) {
            std::cerr << "請輸入 1 或 0。\n";
            return 1;
        }
        if (choice == "0") return 0;
    } else if (argc == 2 && std::string_view(argv[1]) == "--help") {
        usage(std::cout);
        return 0;
    } else if (argc != 3) {
        usage(std::cerr);
        return 1;
    }

    double kg, cm;
    if (!readMeasurement(argc == 3 ? argv[1] : nullptr, kg, 0, "請輸入體重（公斤）",
                         "體重請輸入正數，單位為公斤 (kg)。") ||
        !readMeasurement(argc == 3 ? argv[2] : nullptr, cm, 10, "請輸入身高（公分）",
                         "身高請以公分 (cm) 輸入，例如 170。")) {
        return 1;
    }

    const double bmi = calculate(kg, cm);
    if (!std::isfinite(bmi) || bmi <= 0) {
        std::cerr << "數值超出計算範圍。\n";
        return 1;
    }
    std::cout << "BMI " << display(bmi) << " kg/m² · " << category(bmi) << '\n';
    return 0;
}
