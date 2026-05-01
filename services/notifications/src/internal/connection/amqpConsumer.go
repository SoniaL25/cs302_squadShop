package connection

import (
	"context"
	"log"
	"notification-service/src/configs"
	"notification-service/src/internal/connection/handlers"
	"notification-service/src/internal/service"
	"notification-service/src/pkg"
	"sync"

	"github.com/streadway/amqp"
)

// Dependency injection entrypoint
func StartAMQPConsumerServer(ctx context.Context, cfg config.AppConfig, emailerInterface pkg.EmailerInterface) {
	conn := SetupConnection(cfg)
	if conn == nil {
		return
	}
	defer conn.Close()

	// Setup channels for each queue
	depositCh := SetupChannelOnConn(conn, "deposit")
	leaveCh := SetupChannelOnConn(conn, "leave group")
	failCh := SetupChannelOnConn(conn, "delivery fail")
	successCh := SetupChannelOnConn(conn, "delivery success")
	transactionFailCh := SetupChannelOnConn(conn, "transaction fail")

	if depositCh == nil || leaveCh == nil || failCh == nil || successCh == nil || transactionFailCh == nil {
		return
	}

	// Setup dependencies (services + handlers)
	depositHandler, leaveHandler, failHandler, successHandler, transactionFailHandler := SetupDependency(emailerInterface)

	// WaitGroup for goroutines
	var wg sync.WaitGroup
	wg.Add(6)

	go func() {
		defer wg.Done()
		depositHandler.SetupDepositChannel(ctx, depositCh, cfg)
	}()

	go func() {
		defer wg.Done()
		leaveHandler.SetupLeaveGroupChannel(ctx, leaveCh, cfg)
	}()

	go func() {
		defer wg.Done()
		failHandler.SetupDeliveryFailChannel(ctx, failCh, cfg)
	}()

	go func() {
		defer wg.Done()
		successHandler.SetupDeliverySuccessChannel(ctx, successCh, cfg)
	}()

	go func() {
		defer wg.Done()
		transactionFailHandler.SetupTransactionFailChannel(ctx, transactionFailCh, cfg)
	}()

	wg.Wait()
}

// Setup RabbitMQ connection
func SetupConnection(cfg config.AppConfig) *amqp.Connection {
	conn, err := amqp.Dial(cfg.RabbitMQServerURL)
	if err != nil {
		log.Fatalf("AMQP server was unable to setup: %v", err)
	}
	log.Printf("AMQP server connection established!")
	return conn
}

// Generic channel setup
func SetupChannelOnConn(conn *amqp.Connection, name string) *amqp.Channel {
	ch, err := conn.Channel()
	if err != nil {
		log.Fatalf("Failed to open %s channel: %v", name, err)
	}
	log.Printf("%s channel setup!", name)
	return ch
}

// SetupDependency wires services → handlers with emailer
func SetupDependency(emailerInterface pkg.EmailerInterface) (
	*handlers.DepositHandler,
	*handlers.LeaveGroupHandler,
	*handlers.DeliveryFailHandler,
	*handlers.DeliverySuccessHandler,
	*handlers.TransactionFailHandler,
) {
	// Deposit
	depositService := service.DepositService{Emailer: emailerInterface}
	depositHandler := handlers.DepositHandler{DepositService: depositService}

	// Leave Group
	leaveService := service.LeaveGroupService{Emailer: emailerInterface}
	leaveHandler := handlers.LeaveGroupHandler{LeaveGroupService: leaveService}

	// Delivery Fail
	failService := service.DeliveryFailService{Emailer: emailerInterface}
	failHandler := handlers.DeliveryFailHandler{DeliveryFailService: failService}

	// Delivery Success
	successService := service.DeliverySuccessService{Emailer: emailerInterface}
	successHandler := handlers.DeliverySuccessHandler{DeliverySuccessService: successService}

	// Transaction Fail
	transactionFailService := service.TransactionFailService{Emailer: emailerInterface}
	transactionFailHandler := handlers.TransactionFailHandler{TransactionFailService: transactionFailService}

	log.Printf("Dependencies successfully setup!")
	return &depositHandler, &leaveHandler, &failHandler, &successHandler, &transactionFailHandler
}
