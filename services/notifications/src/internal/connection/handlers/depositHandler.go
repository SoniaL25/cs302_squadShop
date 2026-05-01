package handlers

import (
	"context"
	"log"
	"notification-service/src/configs"
	"notification-service/src/internal/service"

	"github.com/streadway/amqp"
)

type DepositHandler struct {
	DepositService service.DepositService
}

func (h *DepositHandler) DeclareQueue(ch *amqp.Channel, queueName string) (amqp.Queue, error) {
	return ch.QueueDeclare(queueName, true, false, false, false, nil)
}

func (h *DepositHandler) SetupConsumer(ch *amqp.Channel, queueName string) (<-chan amqp.Delivery, error) {
	return ch.Consume(queueName, "", true, false, false, false, nil)
}

func (h *DepositHandler) SetupDepositChannel(ctx context.Context, ch *amqp.Channel, cfg config.AppConfig) {
	defer ch.Close()

	q, err := h.DeclareQueue(ch, cfg.DepositQueueName)
	if err != nil {
		log.Panicf("deposit queue declare failed: %v", err)
	}

	msgs, err := h.SetupConsumer(ch, q.Name)
	if err != nil {
		log.Panicf("deposit consumer setup failed: %v", err)
	}

	go func() {
		for {
			select {
			case msg, ok := <-msgs:
				if !ok {
					return
				}
				h.DepositService.SendDepositNotification(msg.Body)
			case <-ctx.Done():
				log.Println("Stopping Deposit handler due to context cancellation.")
				return
			}
		}
	}()

	log.Println("Waiting for Deposit messages...")
	<-ctx.Done()
}
