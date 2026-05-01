package config

import (
	"fmt"
	"os"
)

type AppConfig struct {
	RabbitMQServerURL string

	DepositQueueName     string
	LeaveGroupQueueName  string
	DeliveryFailQueueName string
	DeliverySuccessQueueName string
	TransactionFailQueueName string

	EmailAddress   string
	EmailPassword  string
	SMTPServer     string
	SMTPPort       string
	EmailIdentity  string
}

func SetupEnv() (AppConfig, error) {
	amqpServerURL, err := getVariable("RMQ_URI")
	if err != nil {
		return AppConfig{}, err
	}

	depositQueueName, err := getVariable("DEPOSIT_TOPIC")
	if err != nil {
		return AppConfig{}, err
	}

	leaveGroupQueueName, err := getVariable("LEAVE_GROUP_TOPIC")
	if err != nil {
		return AppConfig{}, err
	}

	deliveryFailQueueName, err := getVariable("DELIVERY_FAIL_TOPIC")
	if err != nil {
		return AppConfig{}, err
	}

	deliverySuccessQueueName, err := getVariable("DELIVERY_SUCCESS_TOPIC")
	if err != nil {
		return AppConfig{}, err
	}

	transactionFailQueueName, err := getVariable("TRANSACTION_FAIL_TOPIC")
	if err != nil {
		return AppConfig{}, err
	}

	emailAddress, err := getVariable("EMAIL_ADDRESS")
	if err != nil {
		return AppConfig{}, err
	}

	emailPassword, err := getVariable("EMAIL_PASSWORD")
	if err != nil {
		return AppConfig{}, err
	}

	smtpServer, err := getVariable("SMTP_SERVER")
	if err != nil {
		return AppConfig{}, err
	}

	smtpPort, err := getVariable("SMTP_PORT")
	if err != nil {
		return AppConfig{}, err
	}

	emailIdentity, err := getVariable("EMAIL_IDENTITY")
	if err != nil {
		return AppConfig{}, err
	}

	return AppConfig{
		RabbitMQServerURL:     amqpServerURL,
		DepositQueueName:      depositQueueName,
		LeaveGroupQueueName:   leaveGroupQueueName,
		DeliveryFailQueueName: deliveryFailQueueName,
		DeliverySuccessQueueName: deliverySuccessQueueName,
		TransactionFailQueueName: transactionFailQueueName,
		EmailAddress:          emailAddress,
		EmailPassword:         emailPassword,
		SMTPServer:            smtpServer,
		SMTPPort:              smtpPort,
		EmailIdentity:         emailIdentity,
	}, nil
}

func getVariable(key string) (string, error) {
	value := os.Getenv(key)
	if len(value) < 1 {
		return "", fmt.Errorf("env variable %v not found", key)
	}
	return value, nil
}
