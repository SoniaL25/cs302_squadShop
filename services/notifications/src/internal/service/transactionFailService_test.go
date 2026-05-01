package service_test

import (
	"encoding/json"
	"notification-service/src/internal/domain"
	"notification-service/src/internal/service"
	"notification-service/src/pkg"
	"testing"

	"github.com/stretchr/testify/assert"
)

func TestTransactionFailService_HappyPath(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.TransactionFailService{Emailer: mockEmailer}

	tx := domain.TransactionFail{
		Amount:        99.0,
		ReceiverEmail: "carol@example.com",
		ReceiverName:  "Carol",
		ProductName:   "Camera",
	}
	body, _ := json.Marshal(tx)

	svc.SendTransactionFailNotification(body)

	assert.Equal(t, 1, len(mockEmailer.FunctionsCalled))
	assert.Equal(t, "SendTransactionFailNotification", mockEmailer.FunctionsCalled[0].FunctionName)
}

func TestTransactionFailService_InvalidJSON(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.TransactionFailService{Emailer: mockEmailer}

	body := []byte("{invalid-json}")

	svc.SendTransactionFailNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}

func TestTransactionFailService_MissingFields(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.TransactionFailService{Emailer: mockEmailer}

	tx := domain.TransactionFail{
		Amount: 99.0,
		// Missing ReceiverEmail and ReceiverName
	}
	body, _ := json.Marshal(tx)

	svc.SendTransactionFailNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}
