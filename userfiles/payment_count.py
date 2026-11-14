from mrjob.job import MRJob


def parse_csv(line):
    return line.strip().split(",") # strip off beginning & ending spaces, 
                                 # and split at whitespaces.



class PaymentCount(MRJob):
    def mapper(self, key, line):
        cols = parse_csv(line)
        if cols:
            payment_method = cols[7]
            yield (payment_method, 1)

    
    def reducer(self, key, values):
        yield key, sum(values)


if __name__ == "__main__":
    PaymentCount.run()