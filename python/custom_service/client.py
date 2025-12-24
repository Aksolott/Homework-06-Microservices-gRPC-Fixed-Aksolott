#!/usr/bin/env python
"""gRPC клиент для сервиса жизненных показателей."""

import logging
import random
import time

import grpc

# Импортируем сгенерированные файлы
from custom_service import metrics_pb2
from custom_service import metrics_pb2_grpc


def run():
    """Основная функция клиента."""
    # Настраиваем логирование
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Адрес сервера
    server_address = 'localhost:50051'

    print(f"Connecting to server at {server_address}...")

    try:
        # Создаем небезопасный канал (без SSL для локальной разработки)
        with grpc.insecure_channel(server_address) as channel:
            # Создаем stub (клиент) для сервиса
            stub = metrics_pb2_grpc.VitalSignsServiceStub(channel)

            # Тестовый user_id
            user_id = "user_123"

            print("\n=== Step 1: Generating heart rate metrics ===")

            # Генерируем 5-10 случайных значений пульса (HEART_RATE)
            # Нормальный пульс для взрослого человека: 60-100 ударов в минуту
            num_metrics = random.randint(5, 10)
            heart_rates = []

            for i in range(num_metrics):
                # Генерируем случайное значение пульса от 60 до 100
                heart_rate = random.randint(60, 100)
                heart_rates.append(heart_rate)

                # Создаем запрос
                request = metrics_pb2.MetricRequest(
                    user_id=user_id,
                    type=metrics_pb2.HEART_RATE,
                    value=float(heart_rate),
                    timestamp=int(time.time())
                )

                # Отправляем метрику на сервер
                print(f"Sending metric {i + 1}/{num_metrics}: {heart_rate} bpm")
                response = stub.RecordMetric(request)

                if response.success:
                    print(f"  ✓ Success: {response.message}")
                else:
                    print(f"  ✗ Error: {response.message}")

                # Небольшая задержка между запросами для имитации реальных данных
                time.sleep(0.5)

            print(f"\nSent {num_metrics} heart rate metrics")
            print(f"Values: {heart_rates}")

            # Небольшая пауза перед запросом среднего
            print("\nWaiting 2 seconds before requesting average...")
            time.sleep(2)

            print("\n=== Step 2: Requesting average heart rate ===")

            # Создаем запрос на получение среднего значения
            avg_request = metrics_pb2.AverageRequest(
                user_id=user_id,
                type=metrics_pb2.HEART_RATE
            )

            # Получаем среднее значение
            print("Requesting average...")
            avg_response = stub.GetAverage(avg_request)

            print(f"\n=== Results ===")
            print(f"User ID: {user_id}")
            print(f"Metric Type: HEART_RATE")
            print(f"Number of measurements: {avg_response.count}")
            print(f"Average heart rate: {avg_response.average_value:.2f} bpm")

            # Вычисляем ожидаемое среднее для проверки
            expected_avg = sum(heart_rates) / len(heart_rates)
            print(f"Expected average: {expected_avg:.2f} bpm")

            # Проверяем корректность расчета
            if abs(avg_response.average_value - expected_avg) < 0.01:
                print("✓ Average calculation is correct!")
            else:
                print("⚠ Warning: Average calculation might be incorrect")

            # Дополнительный тест: запрос для несуществующего пользователя
            print("\n=== Step 3: Testing with non-existent user ===")
            non_existent_request = metrics_pb2.AverageRequest(
                user_id="non_existent_user",
                type=metrics_pb2.HEART_RATE
            )
            non_existent_response = stub.GetAverage(non_existent_request)
            print(
                f"Non-existent user result: average={non_existent_response.average_value}, count={non_existent_response.count}")

            # Дополнительный тест: отправка STRESS_LEVEL метрики
            print("\n=== Step 4: Testing STRESS_LEVEL metric ===")
            stress_request = metrics_pb2.MetricRequest(
                user_id=user_id,
                type=metrics_pb2.STRESS_LEVEL,
                value=float(random.randint(20, 80)),  # Уровень стресса 20-80%
                timestamp=int(time.time())
            )
            stress_response = stub.RecordMetric(stress_request)
            print(f"Stress level recorded: {stress_response.message}")

            print("\n=== Client finished successfully ===")

    except grpc.RpcError as e:
        print(f"gRPC Error: {e.code()} - {e.details()}")
        logging.error(f"RPC error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
        logging.error(f"Unexpected error: {e}")


def main():
    """Точка входа для запуска клиента."""
    run()


if __name__ == '__main__':
    main()