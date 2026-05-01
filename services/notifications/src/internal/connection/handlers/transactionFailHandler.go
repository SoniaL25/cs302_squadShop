package handlers

import (
	"context"
	"log"
	"notification-service/src/configs"
	"notification-service/src/internal/service"

	"github.com/streadway/amqp"
)

type TransactionFailHandler struct {
	TransactionFailService service.TransactionFailService
}

func (h *TransactionFailHandler) DeclareQueue(ch *amqp.Channel, queueName string) (amqp.Queue, error) {
	return ch.QueueDeclare(queueName, true, false, false, false, nil)
}

func (h *TransactionFailHandler) SetupConsumer(ch *amqp.Channel, queueName string) (<-chan amqp.Delivery, error) {
	return ch.Consume(queueName, "", true, false, false, false, nil)
}

func (h *TransactionFailHandler) SetupTransactionFailChannel(
	ctx context.Context, 
	ch *amqp.Channel, 
	cfg config.AppConfig,
) {
	defer ch.Close()

	q, err := h.DeclareQueue(ch, cfg.TransactionFailQueueName)
	if err != nil {
		log.Panicf("transaction fail queue declare failed: %v", err)
	}

	msgs, err := h.SetupConsumer(ch, q.Name)
	if err != nil {
		log.Panicf("transaction fail consumer setup failed: %v", err)
	}

	go func() {
		for {
			select {
			case msg, ok := <-msgs:
				if !ok {
					return
				}
				h.TransactionFailService.SendTransactionFailNotification(msg.Body)
			case <-ctx.Done():
				log.Println("Stopping TransactionFail handler due to context cancellation.")
				return
			}
		}
	}()

	log.Println("Waiting for Transaction Fail messages...")
	<-ctx.Done()
}
