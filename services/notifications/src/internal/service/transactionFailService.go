package service

import (
	"log"
	"notification-service/src/internal/dto"
	"notification-service/src/pkg"
)

type TransactionFailService struct {
	Emailer pkg.EmailerInterface
}

func (s TransactionFailService) SendTransactionFailNotification(jsonBody []byte) {
	transactionFail, err := dto.MapJSONToTransactionFail(jsonBody)
	if err != nil {
		log.Printf("Error mapping JSON to TransactionFail: %s", err)
		return
	}

	if transactionFail.ReceiverEmail == "" || transactionFail.ReceiverName == "" {
		log.Printf("TransactionFail parameters missing: %+v", transactionFail)
		return
	}

	s.Emailer.SendTransactionFailNotification(*transactionFail)
}
