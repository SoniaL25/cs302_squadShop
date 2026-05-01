package service

import (
	"notification-service/src/internal/dto"
	"notification-service/src/pkg"
	"log"
)

type DeliverySuccessService struct {
	Emailer pkg.EmailerInterface
}

func (s DeliverySuccessService) SendDeliverySuccessNotification(jsonBody []byte) {
	success, err := dto.MapJSONToDeliverySuccess(jsonBody)
	if err != nil {
		log.Printf("Error mapping delivery success JSON: %s", err)
		return
	}

	if success.ReceiverEmail == "" || success.ReceiverName == "" {
		log.Printf("Delivery success parameters insufficient: %+v", success)
		return
	}

	log.Printf("Delivery success mapped for sending to email")
	s.Emailer.SendDeliverySuccessNotification(*success)
}
