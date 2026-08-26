from pyredisx.protocol.resp import (
    encode_simple_string,
    encode_bulk_string,
    encode_integer,
    encode_error,
    encode_null,
)


class CommandExecutor:

    def __init__(self, storage,ttl_manager,aof_manager,metrics):
        self.storage = storage
        self.ttl_manager=ttl_manager
        self.aof_manager = aof_manager
        self.metrics=metrics


    def execute(self, command_parts: list[str],replay=False) -> str:

        if not command_parts:
            return encode_error("ERR empty command")

        command = command_parts[0].upper()
        args = command_parts[1:]

        if command == "SET":
            return self.handle_set(args,replay)

        elif command == "GET":
            return self.handle_get(args)

        elif command == "DEL":
            return self.handle_del(args)
        
        elif command == "EXISTS":
            return self.handle_exists(args)
        elif command=="INCR":
            return self.handle_incr(args,replay)
        elif command == "LPUSH":
            return self.handle_lpush(args)

        elif command == "RPUSH":
            return self.handle_rpush(args)

        elif command == "LPOP":
            return self.handle_lpop(args)

        elif command == "RPOP":
            return self.handle_rpop(args)       
        elif command == "SADD":
            return self.handle_sadd(args)

        elif command == "SISMEMBER":
            return self.handle_sismember(args)
        elif command == "EXPIRE":
            return self.handle_expire(args) 
        elif command == "INFO":
            return self.handle_info(args)               
        else:
            return encode_error(
                f"ERR unknown command '{command}'"
            )

    def handle_set(self, args: list[str],replay=False) -> str:

        if len(args) != 2:
            return encode_error(
                "ERR SET requires key and value"
            )

        key = args[0]
        value = args[1]

        self.storage.set(key, value)
        if not replay:
            self.aof_manager.append(
                ["SET", key, value]
            )
                # RESP simple string
        return encode_simple_string("OK")


    def handle_get(self, args: list[str]) -> str:

        if len(args) != 1:
            return encode_error(
                "ERR GET requires one key"
            )

        key = args[0]
         # Lazy expiration check
        if self.ttl_manager.is_expired(key):
            return encode_null()
        value = self.storage.get(key)
            
        if value is None:
            # RESP null
            return encode_null()

        # RESP bulk string
        return encode_bulk_string(value)


    def handle_del(self, args: list[str]) -> str:

        if len(args) != 1:
            return encode_error(
                "ERR DEL requires one key"
            )

        key = args[0]

        deleted = self.storage.delete(key)

        # bool -> integer
        # True  -> 1
        # False -> 0
        return encode_integer(1 if deleted else 0)
    def handle_exists(self, args: list[str]) -> str:
    
            if len(args) != 1:
                return encode_error(
                    "ERR EXISTS requires one key"
                )
    
            exists = self.storage.exists(args[0])
    
            return encode_integer(1 if exists else 0)
    
    
    def handle_incr(self, args: list[str],replay=False) -> str:

        if len(args) != 1:
            return encode_error(
                "ERR INCR requires one key"
            )

        try:
            value = self.storage.incr(args[0])
            if not replay:
                self.aof_manager.append(
                    ["INCR", args[0]]
)            
            return encode_integer(value)

        except ValueError as error:
            return encode_error(f"ERR {error}")
    def handle_lpush(self, args: list[str]) -> str:

        if len(args) != 2:
            return encode_error("ERR LPUSH requires key and value")

        key = args[0]
        value = args[1]

        try:
            length = self.storage.lpush(key, value)
            return encode_integer(length)

        except TypeError as error:
            return encode_error(str(error))


    def handle_rpush(self, args: list[str]) -> str:

        if len(args) != 2:
            return encode_error("ERR RPUSH requires key and value")

        key = args[0]
        value = args[1]

        try:
            length = self.storage.rpush(key, value)
            return encode_integer(length)

        except TypeError as error:
            return encode_error(str(error))


    def handle_lpop(self, args: list[str]) -> str:

        if len(args) != 1:
            return encode_error("ERR LPOP requires one key")

        try:
            value = self.storage.lpop(args[0])

            if value is None:
                return encode_null()

            return encode_bulk_string(value)

        except TypeError as error:
            return encode_error(str(error))


    def handle_rpop(self, args: list[str]) -> str:

        if len(args) != 1:
            return encode_error("ERR RPOP requires one key")

        try:
            value = self.storage.rpop(args[0])

            if value is None:
                return encode_null()

            return encode_bulk_string(value)

        except TypeError as error:
            return encode_error(str(error))        
        
    def handle_sadd(self, args: list[str]) -> str:

        if len(args) != 2:
            return encode_error("ERR SADD requires key and member")

        try:
            added = self.storage.sadd(args[0], args[1])
            self.aof_manager.append(
                ["SADD", args[0], args[1]]
            )            
            return encode_integer(added)

        except TypeError as error:
            return encode_error(str(error))


    def handle_sismember(self, args: list[str]) -> str:

        if len(args) != 2:
            return encode_error("ERR SISMEMBER requires key and member")

        try:
            exists = self.storage.sismember(args[0], args[1])

            return encode_integer(1 if exists else 0)

        except TypeError as error:
            return encode_error(str(error))  


    def handle_expire(self, args: list[str]) -> str:

        if len(args) != 2:
            return encode_error("ERR EXPIRE requires key and seconds")

        key = args[0]

        try:
            seconds = int(args[1])
        except ValueError:
            return encode_error("ERR seconds must be an integer")

        success = self.ttl_manager.expire(key, seconds)

        return encode_integer(1 if success else 0)        

    def handle_info(self, args: list[str]) -> str:

        if len(args) != 0:
            return encode_error("ERR INFO takes no arguments")

        stats = self.metrics.get_stats()

        stats["keys"] = self.storage.dbsize()

        info = (
            f"connected_clients:{stats['connected_clients']}\n"
            f"total_commands:{stats['total_commands']}\n"
            f"keys:{stats['keys']}\n"
            f"uptime_seconds:{stats['uptime_seconds']}"
        )

        return encode_bulk_string(info)    