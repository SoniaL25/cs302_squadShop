package handlers

import (
	"context"
	"log"
	"notification-service/src/configs"
	"notification-service/src/internal/service"

	"github.com/streadway/amqp"
)

type DeliveryFailHandler struct {
	DeliveryFailService service.DeliveryFailService
}

func (h *DeliveryFailHandler) DeclareQueue(ch *amqp.Channel, queueName string) (amqp.Queue, error) {
	return ch.QueueDeclare(queueName, true, false, false, false, nil)
}

func (h *DeliveryFailHandler) SetupConsumer(ch *amqp.Channel, queueName string) (<-chan amqp.Delivery, error) {
	return ch.Consume(queueName, "", true, false, false, false, nil)
}

func (h *DeliveryFailHandler) SetupDeliveryFailChannel(ctx context.Context, ch *amqp.Channel, cfg config.AppConfig) {
	defer ch.Close()

	q, err := h.DeclareQueue(ch, cfg.DeliveryFailQueueName)
	if err != nil {
		log.Panicf("delivery fail queue declare failed: %v", err)
	}

	msgs, err := h.SetupConsumer(ch, q.Name)
	if err != nil {
		log.Panicf("delivery fail consumer setup failed: %v", err)
	}

	go func() {
		for {
			select {
			case msg, ok := <-msgs:
				if !ok {
					return
				}
				h.DeliveryFailService.SendDeliveryFailNotification(msg.Body)
			case <-ctx.Done():
				log.Println("Stopping Delivery Fail handler due to context cancellation.")
				return
			}
		}
	}()

	log.Println("Waiting for Delivery Fail messages...")
	<-ctx.Done()
}
