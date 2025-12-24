#!/usr/bin/env python
"""gRPC сервер для сервиса жизненных показателей."""

import logging
from collections import defaultdict
from concurrent import futures
import time

import grpc

# Импортируем сгенерированные файлы
from custom_service import metrics_pb2
from custom_service import metrics_pb2_grpc


class VitalSignsService(metrics_pb2_grpc.VitalSignsServiceServicer):
    """Реализация сервиса жизненных показателей."""

    def __init__(self):
        # Храним метрики в памяти: {user_id: {metric_type: [values]}}
        self.metrics = defaultdict(lambda: defaultdict(list))
        super().__init__()

    def RecordMetric(self, request, context):
        """Сохраняет одну метрику."""
        try:
            # Получаем данные из запроса
            user_id = request.user_id
            metric_type = request.type
            value = request.value

            # Валидация данных
            if not user_id:
                return metrics_pb2.MetricResponse(
                    success=False,
                    message="User ID is required"
                )

            if metric_type == metrics_pb2.UNKNOWN:
                return metrics_pb2.MetricResponse(
                    success=False,
                    message="Metric type cannot be UNKNOWN"
                )

            # Сохраняем значение
            self.metrics[user_id][metric_type].append(value)

            # Логируем для отладки
            logging.info(f"Saved metric: user={user_id}, type={metric_type}, value={value}")

            return metrics_pb2.MetricResponse(
                success=True,
                message=f"Metric recorded successfully for user {user_id}"
            )

        except Exception as e:
            logging.error(f"Error recording metric: {e}")
            return metrics_pb2.MetricResponse(
                success=False,
                message=f"Error: {str(e)}"
            )

    def GetAverage(self, request, context):
        """Возвращает среднее значение метрик для пользователя и типа."""
        try:
            user_id = request.user_id
            metric_type = request.type

            # Проверяем наличие данных
            if user_id not in self.metrics:
                return metrics_pb2.AverageResponse(
                    average_value=0.0,
                    count=0
                )

            user_metrics = self.metrics[user_id]
            if metric_type not in user_metrics:
                return metrics_pb2.AverageResponse(
                    average_value=0.0,
                    count=0
                )

            # Получаем все значения для указанного типа метрики
            values = user_metrics[metric_type]

            if not values:
                return metrics_pb2.AverageResponse(
                    average_value=0.0,
                    count=0
                )

            # Вычисляем среднее
            average = sum(values) / len(values)

            logging.info(
                f"Calculated average for user={user_id}, type={metric_type}: {average} from {len(values)} values")

            return metrics_pb2.AverageResponse(
                average_value=average,
                count=len(values)
            )

        except Exception as e:
            logging.error(f"Error calculating average: {e}")
            # Возвращаем пустой ответ при ошибке
            return metrics_pb2.AverageResponse(
                average_value=0.0,
                count=0
            )


def serve():
    """Запускает gRPC сервер."""
    # Настраиваем логирование
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Создаем сервер с пулом потоков
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    # Добавляем сервис
    metrics_pb2_grpc.add_VitalSignsServiceServicer_to_server(
        VitalSignsService(), server
    )

    # Назначаем порт
    port = 50051
    server.add_insecure_port(f'[::]:{port}')

    # Запускаем сервер
    server.start()
    logging.info(f"Server started on port {port}")

    try:
        # Бесконечный цикл для поддержания работы сервера
        while True:
            time.sleep(86400)  # Один день
    except KeyboardInterrupt:
        logging.info("Shutting down server...")
        server.stop(0)
        logging.info("Server stopped")


def main():
    """Точка входа для запуска сервера."""
    serve()


if __name__ == '__main__':
    main()