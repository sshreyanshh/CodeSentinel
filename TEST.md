#include <iostream>
using namespace std;

int main() {
    int sum = 0;
    for (int i = 1; i <= 6; i++) {
        if (i % 2 == 0) {
            sum += i;
        }
    }
    cout << "Sum of even numbers: " << sum << endl;
    return 0;
}

#include <iostream>
using namespace std;

int main() {
    int age;
    cout << "Enter your age: ";
    cin >> age;

    if (age >= 18) {
        cout << "Adult" << endl;
    } else {
        cout << "Under 18" << endl;
    }
    return 0;
}

#include <iostream>
#include <string>

int main() {
    std::string message = "Ready";
    int count = 3;

    while (count > 0) {
        std::cout << message << ": " << count << std::endl;
        count--;
    }
    return 0;
}

int main() {
    int total = 12
    cout << total << endl;
    return 0;
}

int main() {
    int value = 8;
    int result = value * ;
    cout << result;
    return 0;
}

int main() {
    int total = 0;
    for (int i = 0; i < 4 i++) {
        total += i;
    }
    cout << total;
    return 0;
}