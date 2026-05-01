package service

import (
	"notification-service/src/internal/dto"
	"notification-service/src/pkg"
	"log"
)

type DepositService struct {
	Emailer pkg.EmailerInterface
}

func (s DepositService) SendDepositNotification(jsonBody []byte) {
	deposit, err := dto.MapJSONToDeposit(jsonBody)
	if err != nil {
		log.Printf("Error mapping deposit JSON: %s", err)
		return
	}

	if deposit.ReceiverEmail == "" || deposit.ReceiverName == "" {
		log.Printf("Deposit parameters insufficient: %+v", deposit)
		return
	}

	log.Printf("Deposit mapped for sending to email")
	s.Emailer.SendDepositNotification(*deposit)
}
