package service

import (
	"notification-service/src/internal/dto"
	"notification-service/src/pkg"
	"log"
)

type DeliveryFailService struct {
	Emailer pkg.EmailerInterface
}

func (s DeliveryFailService) SendDeliveryFailNotification(jsonBody []byte) {
	fail, err := dto.MapJSONToDeliveryFail(jsonBody)
	if err != nil {
		log.Printf("Error mapping delivery fail JSON: %s", err)
		return
	}

	if fail.ReceiverEmail == "" || fail.ReceiverName == "" {
		log.Printf("Delivery fail parameters insufficient: %+v", fail)
		return
	}

	log.Printf("Delivery fail mapped for sending to email")
	s.Emailer.SendDeliveryFailNotification(*fail)
}
